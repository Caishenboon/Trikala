"""Only adapt local form values to existing application contracts."""

from datetime import date, datetime, time, timezone, timedelta
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
import re

from sanji_engine.public import execute, replay
from solo import contracts

SUBJECT = UUID(int=1)


class InputError(ValueError):
    pass


def check(condition, message):
    if not condition:
        raise InputError(message)


def time_zone(name):
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError):
        raise InputError(
            "找不到该时区，请输入有效的 IANA 名称，例如 Asia/Shanghai。"
        ) from None


def civil(day, clock, zone):
    check(
        isinstance(clock, str)
        and re.fullmatch(r"[0-9]{2}:[0-9]{2}(:[0-9]{2})?", clock),
        "请按 24 小时制填写时刻。",
    )
    naive = datetime.combine(day, time.fromisoformat(clock))
    check(naive.tzinfo is None, "出生时刻请填写当地钟表时间。")
    # A gap has no UTC instant. A fold has two. Neither may be guessed.
    candidates = {
        naive.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
        for fold in (0, 1)
    }
    valid = [
        c.astimezone(zone)
        for c in candidates
        if c.astimezone(zone).replace(tzinfo=None) == naive
    ]
    check(valid, "该时刻因夏令时跳时而不存在，请核实原始时间。")
    check(
        len(valid) == 1,
        "该时刻发生夏令时回拨，有两种可能。当前方案不自动选取，请核实。",
    )
    return valid[0]


def check_unknown_time(data):
    """Avoid presenting a normal 24-hour enumeration on a transition date."""
    day = date.fromisoformat(data["day"])
    zone = time_zone(data["zone"])
    a = datetime.combine(day, time(0), tzinfo=zone)
    b = datetime.combine(day + timedelta(days=1), time(0), tzinfo=zone)
    check(
        a.utcoffset() == b.utcoffset()
        and a.utcoffset() == a.replace(fold=1).utcoffset(),
        "这一天当地时差发生变化。无出生时刻时不能可靠枚举，请核实时刻。",
    )


def lunar_reference(day, clock, zone):
    """A civil-date reference, limited to a verified UTC+8 conversion policy."""
    from lunar_python import Solar

    d = date.fromisoformat(day)
    check(1901 <= d.year <= 2099, "对照支持 1901 至 2099 年。")
    dt = civil(d, clock, time_zone(zone))
    check(
        dt.utcoffset() == timedelta(hours=8),
        "自动对照限当时为 UTC+8 的民用日期，其余时区请手核农历。",
    )
    lunar = Solar.fromYmd(d.year, d.month, d.day).getLunar()
    return dict(
        year=lunar.getYear(),
        month=abs(lunar.getMonth()),
        leap=lunar.getMonth() < 0,
        lunar=lunar.getDay(),
        hour=(dt.hour + 1) // 2 % 12,
        legal=dt.isoformat(),
        label=lunar.toString(),
        version="lunar-python/1.4.8",
    )


def build(data, entries, stamp, *, _legacy=False):
    mode = data["mode"]
    if not (_legacy and mode == "记录"):
        check(
            not {"tags", "kind", "direction", "confirmed_tags"}.intersection(data),
            "请仅提交原始资料。",
        )
    check(
        all(isinstance(v, str) and len(v) <= 2000 for v in data.values()), "请缩短文字"
    )
    check(data["title"].strip() and len(data["title"]) <= 60, "请填写标题，最多 60 字")
    if mode in {"随记", "观修", "回看", "记录", "八字"}:
        check(
            re.fullmatch("[0-9]{4}-[0-9]{2}-[0-9]{2}", data["day"]),
            "日期应当按年、月、日完整填写。",
        )
        try:
            date.fromisoformat(data["day"])
        except ValueError:
            raise InputError("日期不存在，请核对年月日。") from None
    run = "solo-v1"
    if mode == "八字":
        day = date.fromisoformat(data["day"])
        zone = time_zone(data["zone"])
        check(day <= datetime.now(zone).date(), "出生日期不能在未来")
        if data["clock"]:
            civil(day, data["clock"], zone)
        check(data["place"].strip(), "请填写出生地。")
        check(
            all(re.fullmatch(r"-?[0-9]+(\.[0-9]+)?", data[k]) for k in ("lat", "lon")),
            "请填写十进制经纬度。",
        )
        clock = time.fromisoformat(data["clock"]).isoformat() if data["clock"] else None
        check(
            -90 <= float(data["lat"]) <= 90 and -180 <= float(data["lon"]) <= 180,
            "经纬度越界",
        )
        record = dict(
            local_date=str(day),
            local_time=clock,
            calendar_type="gregorian",
            time_precision="minute" if clock else "unknown",
            timezone_id=data["zone"],
            place=dict(
                latitude=data["lat"],
                longitude=data["lon"],
                name=data["place"],
                precision="city",
            ),
            user_confirmed=True,
        )
        payload = dict(
            profile_id="BAZI.PROFILE.CIVIL_MIDNIGHT.CANDIDATE.V1",
            profile_version="1.0.0",
            birth_record=record,
            input_provenance={
                k: "user_input"
                for k in ("local_date", "local_time", "timezone_id", "coordinates")
            },
        )
        return [contracts.bazi_request(payload, run)]
    if mode == "紫微":
        check(
            datetime.fromisoformat(data["legal"]).tzinfo is not None,
            "法定时间需带 UTC 偏移",
        )
        dt = datetime.fromisoformat(data["legal"])
        zone = time_zone(data["zone"])
        check(
            dt.astimezone(zone).utcoffset() == dt.utcoffset(),
            "法定时差与所选时区不一致。",
        )
        check(dt.date() <= datetime.now(zone).date(), "出生日期不能在未来。")
        check(
            data["sex"] in ("male", "female") and 0 <= int(data["hour"]) <= 11,
            "请核对性别和时支。",
        )
        check(
            1600 <= int(data["target"]) <= 3000
            and 1600 <= int(data["year"]) <= 2600
            and 1 <= int(data["month"]) <= 12
            and 1 <= int(data["lunar"]) <= 30,
            "请核对农历日期和目标年。",
        )
        if data.get("conversion") in ("reference", "manual"):
            check(data.get("confirmed") == "on", "请先核对并确认农历与时支。")
            check(
                (dt.hour + 1) // 2 % 12 == int(data["hour"]),
                "时支与民用时刻不一致，请核实。",
            )
            check(
                dt.year - int(data["year"]) in (0, 1),
                "农历年与公历年份相差过大，请核实。",
            )
        if data.get("conversion") == "reference":
            ref = lunar_reference(
                dt.date().isoformat(), dt.time().isoformat(), data["zone"]
            )
            check(
                all(int(data[k]) == ref[k] for k in ("year", "month", "lunar", "hour"))
                and ("leap" in data) == ref["leap"],
                "对照后资料发生变化，请重新换算或改用手核。",
            )
        payload = dict(
            profile_id="ZIWEI.SANHE.MANUAL_LUNAR.LEAP_SAME_MONTH.V1",
            profile_version="1.0.0",
            target_year=int(data["target"]),
            lunar_birth=dict(
                year=int(data["year"]),
                month=int(data["month"]),
                day=int(data["lunar"]),
                is_leap_month="leap" in data,
                hour_branch_index=int(data["hour"]),
                traditional_sex=data["sex"],
            ),
            calendar_provenance=dict(
                conversion_method="manual_verified_lunar_input",
                timezone_id=data["zone"],
                historical_legal_time=data["legal"],
                user_confirmed=True,
                synthetic=False,
            ),
        )
        return [contracts.ziwei_request(payload, run)]
    if mode == "易经":
        tosses = [data[str(i)] for i in range(1, 7)]
        check(
            all(re.fullmatch("[23]{3}", t) for t in tosses), "每爻需填三枚钱的值 2 或 3"
        )
        request = dict(
            schema_version="engine-request/1.0.0",
            engine_api_version="1.0",
            run_id=run,
            run_mode="research_preview",
            requested_modules=["yijing"],
            input_snapshot=dict(
                operation="cast_physical_three_coin",
                method_id="YIJING.THREE_COIN.PHYSICAL.MECHANICAL.V1",
                method_version="1.0.0",
                input_order="bottom_to_top",
                tosses=[
                    dict(line_position=i, coin_values=list(map(int, t)))
                    for i, t in enumerate(tosses, 1)
                ],
            ),
            ruleset_bundle_id="yijing-three-coin-mechanical-0.1.0",
            data_versions=dict(
                tzdb="not_used",
                ephemeris="not_used",
                calendar_dataset="not_used",
                yijing_hexagram_mapping="king-wen-hexagrams/1.0.0",
            ),
            deterministic_context=dict(
                as_of=stamp, random_method="none", random_seed=None
            ),
        )
        return [request]
    if mode in ("随记", "回看"):
        check(
            date.fromisoformat(data["day"]) <= date.today() + timedelta(days=1),
            "记录日期超出范围。",
        )
        check(data["note"].strip(), "请写下一句观察。")
        if mode == "回看":
            check(
                data["outcome"] in ("已做到", "想调整", "继续观察"), "请标记回看状态。"
            )
        return []
    if mode == "观修":
        check(
            data["theme"] in {"precious", "change", "cycle", "action", "kindness"},
            "请选取今日主题。",
        )
        check(
            date.fromisoformat(data["day"]) <= date.today() + timedelta(days=1),
            "不可给未来日期写回看。",
        )
        check(data["note"].strip(), "请写下至少一句观察。")
        check(len(data.get("intent", "")) <= 240, "行动请控制在 240 字以内。")
        check(0 <= int(data.get("seconds", "0")) <= 86400, "请核对计时。")
        return []
    if mode == "记录":
        fields = {"mode", "title", "day", "note"}
        if _legacy:
            fields.update(("kind", "direction", "tags"))
        check(set(data) == fields, "请填写日期、标题与原文。")
        check(
            date.fromisoformat(data["day"]) <= date.today() + timedelta(days=1),
            "记录日期不能在未来",
        )
        check(data["note"].strip(), "请写下原始记录")
        if _legacy:
            check(
                data["kind"] in contracts.NODE_BY_DIMENSION
                and data["direction"] in ("positive", "negative", "neutral")
                and len(data["tags"]) <= 120,
                "旧卷的原始资料不完整。",
            )
        return []
    check(mode in {"六象", "命势", "宿世", "中阴", "缘契"}, "请选择现有工具。")
    check(entries, "请先选择至少一条研究素材。")
    if _legacy:
        # Only used when verifying an existing archive. No live form selects it.
        check(
            all({"kind", "direction", "tags"} <= d.keys() for _, d in entries),
            "旧卷的来源资料不完整。",
        )
        facts = [
            contracts._record_fact(
                record_id=str(UUID(int=i)),
                dimension_id=d["kind"],
                occurred_on=d["day"],
                state="confirmed_tag" if d["tags"] else "observed",
                direction=d["direction"],
                tags=d["tags"].split(),
                consent_active=False,
            )
            for i, d in entries
        ]
    else:
        # Even when reanalysing old records, project only the dates and IDs.
        run = "solo-dates-v1"
        facts = [
            dict(
                contracts._record_fact(
                    record_id=str(UUID(int=i)),
                    dimension_id="lx_shi",
                    occurred_on=d["day"],
                    state="observed",
                    direction="neutral",
                    consent_active=False,
                ),
                fact_kind="coverage",
            )
            for i, d in entries
        ]
    if mode == "六象":
        return [contracts.liuxiang_request(SUBJECT, facts, [], run, stamp)]
    if mode == "命势":
        return [
            contracts.trend_request(
                SUBJECT,
                [contracts._factor(f) for f in facts],
                run,
                dict(
                    as_of=stamp,
                    start_date=min(d["day"] for _, d in entries),
                    end_date=stamp[:10],
                    granularity="year",
                    future_bucket_count=2 if _legacy else 0,
                ),
            )
        ]
    topic = {"宿世": "sushe", "中阴": "zhongyin_life", "缘契": "yuanqi"}[mode]
    return [
        contracts.topic_request(
            SUBJECT, topic, contracts._topic_facts(facts, set()), run, stamp, None
        )
    ]


def calculate(data, entries, stamp, *, _legacy=False):
    requests = build(data, entries, stamp, _legacy=_legacy)
    results = [execute(r) for r in requests]
    if data["mode"] == "易经" and data.get("stem"):
        check(
            len(data["stem"]) == 1 and data["stem"] in "甲乙丙丁戊己庚辛壬癸",
            "日干无效。",
        )
        lines = results[0]["module_results"]["yijing"]["result"]["lines"]
        stem = "甲乙丙丁戊己庚辛壬癸".index(data["stem"])
        adapter = contracts.najia_adapter(
            dict(
                liuyao=dict(
                    lines=[line["sum"] for line in lines],
                    day_stem_index=stem,
                    question_type="general_trend",
                    method_profile=dict(
                        profile_id="liuyao-jingfang-najia-v1", version="1.0.0"
                    ),
                )
            )
        )
        requests.append(contracts.najia_request(adapter, "solo-najia"))
        results.append(execute(requests[-1]))
    return dict(data=data, requests=requests, results=results)


def verify(item):
    check(item["requests"], "原始笔记无计算结果")
    for request, result in zip(item["requests"], item["results"], strict=True):
        fresh = replay(result["replay_manifest"], request)
        check(fresh == result, "重放与存档不一致，请保留原件")


def comparison(data, item):
    """Visible external differential only. Never alter engine snapshots or results."""
    if data["mode"] != "八字" or not data.get("clock"):
        return None
    d = date.fromisoformat(data["day"])
    if not (1901 <= d.year <= 2099):
        return None
    dt = civil(d, data["clock"], time_zone(data["zone"]))
    if dt.utcoffset() != timedelta(hours=8):
        return None
    from lunar_python import Solar

    l = Solar.fromYmdHms(
        dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second
    ).getLunar()
    z = l.getEightChar()
    z.setSect(2)
    ref = [z.getYear(), z.getMonth(), z.getDay(), z.getTime()]
    r = item["results"][0]["module_results"]["bazi"]["result"]
    if len(r["candidates"]) != 1:
        return None
    native = [
        r["candidates"][0]["pillars"][k]["ganzhi"]
        for k in ("year", "month", "day", "hour")
    ]
    return dict(
        source="lunar-python/1.4.8",
        policy="sect 2",
        pillars=ref,
        native=native,
        different=[
            label for label, x, y in zip("年月日时", native, ref, strict=True) if x != y
        ],
    )
