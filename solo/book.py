"""One local book. Originals are append-only, including on reanalysis."""

from datetime import datetime, timezone, timedelta
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from contextlib import closing
from threading import RLock

from .analysis import (
    calculate,
    check,
    comparison,
    verify,
    InputError,
    build,
    lunar_reference,
    check_unknown_time,
)
from .calendar_view import calendar_day

FORMAT = "sanjiguan.personal/2"
RESEARCH = {"命势", "六象", "宿世", "中阴", "缘契"}
PRIVATE = {"观修", "回看", "随记", "记录"}
CALC = RESEARCH | {"八字", "紫微", "易经"}
MAX_IMPORT = 64 * 1024 * 1024


def serialize(data):
    return json.dumps(
        data, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )


def digest(records):
    return sha256(serialize(records).encode("utf-8")).hexdigest()


def package(records):
    return {
        "format": FORMAT,
        "count": len(records),
        "records": records,
        "sha256": digest(records),
    }


def number(value):
    check(type(value) is int and 0 < value < 2**63, "记录编号有误。")
    return value


def current(offset=0):
    check(type(offset) is int and -720 <= offset <= 840, "当地时间偏移有误。")
    return datetime.now(timezone(timedelta(minutes=offset))).isoformat()


def changes(old, new):
    def values(item):
        buckets = item["results"][0]["module_results"]["life-chart"]["result"][
            "buckets"
        ]
        return {
            b["start"]: b["candle"]["close"] if b["candle"] else None for b in buckets
        }

    a, b = values(old), values(new)
    return [
        dict(year=k, before=a.get(k), after=b.get(k))
        for k in sorted(set(a) | set(b))
        if a.get(k) != b.get(k)
    ]


def validate_backup(envelope):
    """Validate every record before touching a destination. A digest is not a signature."""
    check(
        isinstance(envelope, dict) and envelope.get("format") == FORMAT,
        "不是三际观第二版备份。",
    )
    records = envelope["records"]
    check(
        isinstance(records, list)
        and type(envelope["count"]) is int
        and envelope["count"] == len(records),
        "备份条目数量不符。",
    )
    check(envelope["sha256"] == digest(records), "备份校验失败，可能有缺失或修改。")
    seen = {}
    by_id = {}
    for row in records:
        i = number(row["id"])
        check(i not in seen and i < 2**53, "重复的记录编号或编号越界。")
        x = row["item"]
        d = x["data"]
        check(
            isinstance(d, dict)
            and all(
                isinstance(k, str) and isinstance(v, str) and len(v) <= 2000
                for k, v in d.items()
            ),
            "备份字段类型或长度不符。",
        )
        check(d["title"].strip() and len(d["title"]) <= 60, "无效的记录标题。")
        mode = d["mode"]
        check(mode in CALC | PRIVATE, "不支持的记录类型。")
        stamp = datetime.fromisoformat(x["stamp"])
        check(stamp.tzinfo is not None, "缺少记录时间偏移。")
        if x.get("parent") is not None:
            p = number(x["parent"])
            check(
                p < i
                and p in seen
                and (
                    mode in CALC
                    and seen[p] == mode
                    or mode == "回看"
                    and seen[p] in {"观修", "随记"}
                ),
                "原记录链接失效。",
            )
        if mode == "回看":
            check(x.get("parent") is not None, "回看缺少原记录。")
            check(d["day"] >= by_id[x["parent"]]["data"]["day"], "回看时间有误。")
        sources = x["sources"]
        check(
            isinstance(sources, list)
            and all(number(k) < i and seen.get(k) == "记录" for k in sources),
            "研究来源与笔记不匹配。",
        )
        check(
            len(sources) == len(set(sources)) and bool(sources) == (mode in RESEARCH),
            "来源列表无效。",
        )
        if mode in PRIVATE:
            check(x["results"] == [] and x["requests"] == [], "个人笔记不应包含分析。")
            legacy_record = mode == "记录" and {"tags", "kind", "direction"} <= d.keys()
            build(d, [], x["stamp"], _legacy=legacy_record)
        else:
            check(
                len(x["requests"]) == (2 if mode == "易经" and d.get("stem") else 1),
                "计算快照数量不符。",
            )
            expected = {
                "八字": ["bazi"],
                "易经": ["yijing"],
                "紫微": ["ziwei"],
                "命势": ["life-chart"],
            }.get(mode, ["signals", "inference"])
            check(x["requests"][0]["requested_modules"] == expected, "计算类型不符。")
            if len(x["requests"]) > 1:
                check(
                    x["requests"][1]["requested_modules"] == ["traditional-complete"],
                    "纳甲快照无效。",
                )
            # A valid replay alone doesn't bind the user-facing form to the snapshot.
            # Rebuild using the archived timestamp and its exact selected inputs.
            entries = [(k, by_id[k]["data"]) for k in sources]
            legacy_run = mode in RESEARCH and x["requests"][0]["run_id"] == "solo-v1"
            expected_requests = calculate(
                d, entries, x["stamp"], _legacy=legacy_run
            )["requests"]
            if (
                mode == "命势"
                and x["requests"][0]["ruleset_bundle_id"]
                == "life-trend-research-v1.0.0"
            ):
                expected_requests[0]["ruleset_bundle_id"] = "life-trend-research-v1.0.0"
            check(expected_requests == x["requests"], "原始资料与计算快照不匹配。")
            verify(x)
            if "comparison" in x:
                check(
                    mode == "八字" and comparison(d, x) == x["comparison"],
                    "对照资料不一致。",
                )
            if x.get("parent") is not None:
                old = by_id[x["parent"]]
                check(
                    x["data"] == old["data"]
                    and (
                        x["sources"] == old["sources"]
                        or
                        # V1 used every research item present when the revision was made.
                        (
                            "previous_rules" not in x
                            and mode in RESEARCH
                            and x["sources"]
                            == sorted(k for k, m in seen.items() if m == "记录")
                        )
                    ),
                    "重算资料有误。",
                )
                check(
                    x.get("prior") == [v["output_hash"] for v in old["results"]],
                    "旧卷指纹不符。",
                )
                if "previous_rules" in x:
                    check(
                        x["previous_rules"]
                        == [q["ruleset_bundle_id"] for q in old["requests"]],
                        "旧卷版本不符。",
                    )
                if "changes" in x:
                    check(
                        mode == "命势" and changes(old, x) == x["changes"],
                        "差异清单有误。",
                    )
            else:
                check(
                    not ({"prior", "previous_rules", "changes"} & x.keys()),
                    "重算记录缺少原卷。",
                )
        seen[i] = mode
        by_id[i] = x
    return records


def legacy_copy(source):
    """Only an explicitly selected, closed copy of a V1 *single-user* book."""
    path = Path(source).resolve(strict=True)
    check(
        path.is_file() and path.stat().st_size <= MAX_IMPORT, "文件类型或大小不支持。"
    )
    with closing(
        sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    ) as db:
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA query_only=ON")
        check(
            db.execute("PRAGMA integrity_check").fetchone() == ("ok",),
            "原副本完整性校验失败。",
        )
        check(
            db.execute("SELECT type FROM sqlite_schema WHERE name='book'").fetchone()
            == ("table",),
            "请选择第一版单机副本。",
        )
        return package(
            [
                dict(id=i, item=json.loads(v))
                for i, v in db.execute("SELECT id,item FROM book ORDER BY id")
            ]
        )


class Book:
    def __init__(self, path, *, demo=False, name="main"):
        self.name = name
        self.demo = demo
        self.lock = RLock()
        self.db = sqlite3.connect(path, check_same_thread=False, timeout=10)
        self.db.execute("PRAGMA trusted_schema=OFF")
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS book(id INTEGER PRIMARY KEY,stamp TEXT,parent INTEGER,title TEXT,mode TEXT,item TEXT)"
        )

    def close(self):
        self.db.close()

    def read(self, i):
        row = self.db.execute(
            "SELECT item FROM book WHERE id=?", (number(i),)
        ).fetchone()
        check(row is not None, "未找到该记录。")
        return json.loads(row[0])

    def rows(self, query=""):
        result = []
        for i, t, p, title, mode, raw in self.db.execute(
            "SELECT id,stamp,parent,title,mode,item FROM book ORDER BY id DESC"
        ):
            d = json.loads(raw)["data"]
            visible = (v for k, v in d.items() if k not in {"kind", "tags", "direction"})
            if query and query.casefold() not in " ".join(visible).casefold():
                continue
            result.append(
                dict(
                    id=i,
                    stamp=t,
                    parent=p,
                    title=title,
                    mode=mode,
                    day=d["day"] if mode in PRIVATE else t[:10],
                    intent=d.get("intent", ""),
                    theme=d.get("theme", ""),
                    outcome=d.get("outcome", ""),
                    excerpt=d.get("note", "")[:100],
                )
            )
        return result

    def insert(self, x, i=None):
        d = x["data"]
        return self.db.execute(
            "INSERT INTO book(id,stamp,parent,title,mode,item) VALUES(?,?,?,?,?,?)",
            (i, x["stamp"], x.get("parent"), d["title"], d["mode"], serialize(x)),
        ).lastrowid

    def restore(self, envelope, preview=False):
        check(not self.demo, "临时体验卷不接收个人备份。请在自己的电脑恢复。")
        records = validate_backup(envelope)
        if not preview:
            with self.db:
                self.db.execute("BEGIN IMMEDIATE")
                check(
                    not self.db.execute("SELECT 1 FROM book LIMIT 1").fetchone(),
                    "只能恢复到空卷，原卷未改动。",
                )
                for row in records:
                    self.insert(row["item"], row["id"])
        return {"count": len(records), "checksum": envelope["sha256"]}

    def save(self, body, old=None):
        d = old["data"] if old else body["data"]
        mode = d["mode"]
        check(mode in (CALC | PRIVATE), "记录类型不支持。")
        stamp = current(body.get("offset", 0))
        parent = None
        if old:
            parent = number(body["id"])
        elif mode == "回看":
            parent = number(body["parent"])
            check(
                self.read(parent)["data"]["mode"] in ("观修", "随记"),
                "只能回看观修或随记。",
            )
        entries = []
        if mode in RESEARCH:
            selected = old["sources"] if old else body.get("sources")
            check(
                isinstance(selected, list) and len(set(selected)) == len(selected),
                "请逐条选择研究记录。",
            )
            for i in sorted(selected):
                record = self.read(number(i))["data"]
                check(record["mode"] == "记录", "观修和随记不能用于研究专题。")
                entries.append((i, record))
        if mode in PRIVATE:
            check(d["day"] <= stamp[:10], "不能记录未来的日期。")
            if mode == "回看":
                check(
                    d["day"] >= self.read(parent)["data"]["day"],
                    "回看日期不能早于原记录。",
                )
        if mode == "八字" and not d["clock"]:
            check_unknown_time(d)
        if mode == "紫微" and not old:
            check(
                d.get("conversion") in ("reference", "manual"), "请说明农历输入方式。"
            )
        x = calculate(d, entries, stamp)
        x.update(stamp=stamp, parent=parent, sources=[i for i, _ in entries])
        if mode == "八字":
            x["comparison"] = comparison(d, x)
        if old:
            x["prior"] = [v["output_hash"] for v in old["results"]]
            x["previous_rules"] = [q["ruleset_bundle_id"] for q in old["requests"]]
            if mode == "命势":
                x["changes"] = changes(old, x)
        with self.db:
            return {"id": self.insert(x)}

    def perform(self, body):
        with self.lock:
            action = body["action"]
            if action == "state":
                return dict(
                    demo=self.demo,
                    name=self.name,
                    count=self.db.execute("SELECT count(*) FROM book").fetchone()[0],
                )
            if action == "list":
                return self.rows(str(body.get("query", "")).strip())
            if action == "read":
                return self.read(body["id"])
            if action == "save":
                return self.save(body)
            if action in ("again", "verify"):
                item = self.read(body["id"])
                verify(item)
                if action == "again":
                    return self.save(body, item)
                return {"message": "重放一致 · 已核对完整输出与轨迹"}
            if action == "export":
                return package(
                    [
                        dict(id=i, item=json.loads(v))
                        for i, v in self.db.execute(
                            "SELECT id,item FROM book ORDER BY id"
                        )
                    ]
                )
            if action in ("inspect", "restore"):
                return self.restore(body["backup"], preview=action == "inspect")
            if action == "calendar":
                return calendar_day(body["day"])
            if action == "lunar":
                return lunar_reference(body["day"], body["clock"], body["zone"])
            raise InputError("未知操作。")
