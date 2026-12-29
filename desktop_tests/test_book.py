from copy import deepcopy
from datetime import date, timedelta
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from solo.analysis import InputError, calculate, verify
from solo.book import Book, digest, legacy_copy, package, validate_backup
from solo.demo import seed

# Created with the frozen 3cccaa5 application from made-up data only.
V1 = json.loads(
    (Path(__file__).parent / "v1-synthetic.json").read_text(encoding="utf-8")
)
LEGACY_OBS = V1[0]["data"]
OBS = {k: LEGACY_OBS[k] for k in ("mode", "day", "title", "note")}
NOTE = dict(title="一行", mode="随记", day="2024-01-02", note="留给自己的一句。")
DAILY = dict(
    **{**NOTE, "mode": "观修"}, theme="precious", intent="写下后来的事", seconds="30"
)


def make_v1(path):
    with sqlite3.connect(path) as db:
        db.execute(
            "CREATE TABLE book(id INTEGER PRIMARY KEY,stamp TEXT,parent INTEGER,title TEXT,mode TEXT,item TEXT)"
        )
        for i, example in enumerate(V1[:2], 1):
            x = example["original"]
            db.execute(
                "INSERT INTO book VALUES(?,?,?,?,?,?)",
                (
                    i,
                    x["stamp"],
                    None,
                    x["data"]["title"],
                    x["data"]["mode"],
                    json.dumps(x),
                ),
            )
    db.close()


class BookTests(unittest.TestCase):
    def new(self, demo=False):
        book = Book(":memory:", demo=demo)
        self.addCleanup(book.close)
        return book

    def test_old_fictional_case_hashes(self):
        for v in V1:
            d = v["data"]
            with self.subTest(mode=d["mode"]):
                if "original" in v:
                    item = v["original"]
                else:
                    item = calculate(
                        d, [(1, LEGACY_OBS)] if v["sources"] else [], v["stamp"], _legacy=True
                    )
                if v["hashes"]:
                    verify(item)
                self.assertEqual(
                    v["hashes"], [r["output_hash"] for r in item["results"]]
                )

    def test_actual_v1_import_read_only_and_versioned_reanalysis(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "closed-copy.sqlite3"
            make_v1(path)
            before = sha256(path.read_bytes()).hexdigest()
            b = self.new()
            self.assertEqual(2, b.restore(legacy_copy(path))["count"])
            self.assertEqual(before, sha256(path.read_bytes()).hexdigest())
            self.assertEqual(1, len(list(path.parent.iterdir())))
            old = b.read(2)
            verify(old)
            b.perform(dict(action="save", data=OBS))
            new_id = b.perform(dict(action="again", id=2))["id"]
            fresh = b.read(new_id)
            self.assertEqual([1], fresh["sources"])
            self.assertEqual(
                [{"year": "2024", "before": -784, "after": None}], fresh["changes"]
            )
            self.assertEqual(old, b.read(2))
            self.assertEqual(
                "life-trend-research-v1.1.0", fresh["requests"][0]["ruleset_bundle_id"]
            )
            verify(fresh)
            self.assertEqual(4, len(validate_backup(b.perform(dict(action="export")))))

    def test_dates_alone_cannot_turn_into_directional_evidence(self):
        stamp = "2025-01-01T00:00:00+00:00"
        dates = [(i, dict(OBS, day=f"202{i}-02-03")) for i in range(1, 5)]
        old = [
            (i, dict(d, title="别的标题", note="无关文本", kind="lx_meng",
                     tags="旧卷条目", direction="positive" if i % 2 else "negative"))
            for i, d in dates
        ]
        for mode in ("六象", "命势", "中阴", "宿世", "缘契"):
            with self.subTest(mode=mode):
                form = dict(mode=mode, title="时间线")
                x = calculate(form, dates, stamp)
                self.assertEqual(x, calculate(form, old, stamp))
                verify(x)
                request = x["requests"][0]
                self.assertEqual("solo-dates-v1", request["run_id"])
                data = request["input_snapshot"]
                facts = data.get("facts", data.get("factors"))
                self.assertEqual([d["day"] for _, d in dates],
                                 [v["occurred_on"] for v in facts])
                for v in facts:
                    self.assertFalse(v.get("tags") or v.get("confirmed_tags"))
                    self.assertEqual("neutral", v["direction"])
                    self.assertFalse(v.get("magnitude_bp"))
                modules = x["results"][0]["module_results"]
                if mode == "命势":
                    self.assertEqual(0, data["future_bucket_count"])
                    r = modules["life-chart"]["result"]
                    self.assertTrue(all(not b["candle"] for b in r["buckets"]))
                    self.assertFalse(any(b["segment"] == "projected_future" for b in r["buckets"]))
                else:
                    self.assertEqual("insufficient", modules["inference"]["result"]["status"])

    def test_user_ownership_and_later_review(self):
        b = self.new()
        for d in [DAILY, NOTE, OBS]:
            b.perform(dict(action="save", data=d))
        self.assertEqual([2, 1], [r["id"] for r in b.rows("留给自己")])
        d = dict(NOTE, mode="回看", day="2024-01-03", outcome="想调整")
        for i in (1, 2):
            j = b.perform(dict(action="save", data=d, parent=i))["id"]
            self.assertEqual(i, b.read(j)["parent"])
        for i in (1, 2, 4, 5):
            with self.assertRaises(InputError):
                b.perform(
                    dict(
                        action="save", data=dict(mode="命势", title="禁止"), sources=[i]
                    )
                )
            with self.assertRaises(InputError):
                b.perform(dict(action="again", id=i))
        for i in (3, 4, 999):
            with self.assertRaises(InputError):
                b.perform(dict(action="save", data=d, parent=i))
        for invalid in [dict(d, day="2023-12-20"), dict(d, outcome="任意")]:
            with self.assertRaises(InputError):
                b.perform(dict(action="save", data=invalid, parent=1))
        self.assertEqual(5, len(validate_backup(b.perform(dict(action="export")))))
        self.assertFalse(b.read(1)["results"])

    def test_backup_roundtrip_and_atomic_rollback(self):
        b = self.new()
        seed(b)
        for m in ("六象", "命势", "中阴", "宿世", "缘契"):
            j = b.perform(dict(action="save", data=dict(mode=m, title=m), sources=[2]))[
                "id"
            ]
            b.perform(dict(action="again", id=j))
        data = b.perform(dict(action="export"))
        self.assertEqual(16, data["count"])
        copy = self.new()
        self.assertEqual(16, copy.restore(data, preview=True)["count"])
        self.assertEqual([], copy.rows())
        with copy.db:
            copy.db.execute(
                "CREATE TRIGGER fail BEFORE INSERT ON book WHEN new.id=5 BEGIN SELECT RAISE(ABORT,'simulated full disk'); END"
            )
        with self.assertRaises(sqlite3.Error):
            copy.restore(data)
        self.assertEqual([], copy.rows())
        copy.db.execute("DROP TRIGGER fail")
        copy.restore(data)
        self.assertEqual(data, copy.perform(dict(action="export")))
        with self.assertRaises(InputError):
            copy.restore(data)
        self.assertEqual(data, copy.perform(dict(action="export")))
        with self.assertRaises(InputError):
            self.new(demo=True).restore(data)

    def test_backup_does_not_trust_checksum_alone(self):
        src = self.new()
        seed(src)
        original = src.perform(dict(action="export"))
        empty = self.new()

        def reject(backup):
            with self.assertRaises((InputError, ValueError)):
                empty.restore(backup)
            self.assertEqual([], empty.rows())

        reject(dict(original, sha256="0" * 64))
        reject(dict(original, count=10))
        for field, value in [
            ("id", True),
            ("id", 2),
            ("data.day", "2001-02-03"),
            ("sources", [1]),
            ("results.0.output_hash", "bad"),
            ("requests.0.requested_modules", ["yijing"]),
            ("comparison.different", ["时"]),
            ("parent", 1),
        ]:
            with self.subTest(field=field):
                v = deepcopy(original["records"])
                obj = v[2] if field == "id" else v[2]["item"]
                path = field.split(".")
                for key in path[:-1]:
                    obj = obj[int(key) if key.isdigit() else key]
                obj[path[-1]] = value
                reject(package(v))

    def test_research_source_selection_and_input_limits(self):
        b = self.new()
        for bad in [
            dict(DAILY, seconds="-1"),
            dict(DAILY, theme="fake"),
            dict(DAILY, intent="字" * 241),
            dict(NOTE, day=str(date.today() + timedelta(days=3))),
            dict(NOTE, day="2024-02-31"),
            dict(NOTE, note=" "),
            dict(NOTE, note="字" * 2001),
            LEGACY_OBS,
            dict(OBS, tags="石桥"),
            dict(OBS, kind="lx_shi"),
            dict(OBS, direction="positive"),
            dict(OBS, direction="negative"),
            dict(OBS, direction="neutral"),
            dict(OBS, direction="unknown"),
            dict(OBS, kind="unknown"),
            dict(NOTE, mode="unknown"),
            dict(NOTE, title="字" * 61),
        ]:
            with self.assertRaises(InputError):
                b.perform(dict(action="save", data=bad))
        b.perform(dict(action="save", data=OBS))
        for sources in [[], None, [1, 1], [False], [99]]:
            with self.assertRaises(InputError):
                b.perform(
                    dict(
                        action="save",
                        sources=sources,
                        data=dict(mode="六象", title="虚构"),
                    )
                )
        self.assertEqual(1, len(b.rows()))
