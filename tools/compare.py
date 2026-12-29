"""Development-only cross-checks on virtual records. Never import an oracle in the app."""

import json
from datetime import date, timedelta
from pathlib import Path
from importlib.metadata import version
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from solo.runtime import use_local_packages

use_local_packages()
import sxtwl
from lunar_python import Solar
from najia.najia import Najia
from najia.utils import get_najia
from oracle_adapters.ziwei.iztro.adapter import execute as compare_iztro
from solo.analysis import (
    calculate,
    verify,
    lunar_reference,
    civil,
    time_zone,
    InputError,
)

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
AS_OF = "2026-04-01T00:00:00+00:00"


def run(mode, **kwargs):
    item = calculate(dict(mode=mode, title="虚构对照", **kwargs), [], AS_OF)
    verify(item)
    return item


def bazi(d, clock):
    item = run(
        "八字",
        day=str(d),
        clock=clock,
        place="示例城",
        lat="31.23",
        lon="121.47",
        zone="Asia/Shanghai",
    )
    pillars = item["results"][0]["module_results"]["bazi"]["result"]["four_pillars"]
    h, m = map(int, clock.split(":"))
    lunar = Solar.fromYmdHms(d.year, d.month, d.day, h, m, 0).getLunar()
    chart = lunar.getEightChar()
    chart.setSect(2)
    oracle = sxtwl.fromSolar(d.year, d.month, d.day)
    gz = (
        oracle.getYearGZ(),
        oracle.getMonthGZ(),
        oracle.getDayGZ(),
        oracle.getHourGZ(h),
    )
    return dict(
        day=str(d),
        clock=clock,
        engine=" ".join(pillars[k]["ganzhi"] for k in ["year", "month", "day", "hour"]),
        sect2=chart.toString(),
        sxtwl_day_resolution=" ".join(STEMS[x.tg] + BRANCHES[x.dz] for x in gz),
        lichun=pillars["year"]["boundary_wall_datetime"],
    )


def compare_ziwei(d, h, sex):
    clock = f"{h * 2:02}:30"
    lunar = lunar_reference(str(d), clock, "Asia/Shanghai")
    assert not lunar["leap"]
    mine = run(
        "紫微",
        year=str(lunar["year"]),
        month=str(lunar["month"]),
        lunar=str(lunar["lunar"]),
        hour=str(h),
        target="2026",
        zone="Asia/Shanghai",
        legal=lunar["legal"],
        sex=sex,
    )["results"][0]["module_results"]["ziwei"]["result"]
    other = compare_iztro(
        dict(
            lunar_year=lunar["year"],
            lunar_month=lunar["month"],
            lunar_day=lunar["lunar"],
            hour_index=h,
            traditional_sex=sex,
        )
    )

    def project(palaces):
        return {
            p["branch"]: (p["name"], p["heavenly_stem"], sorted(p["major_stars"]))
            for p in palaces
        }

    a = (
        mine["life_palace"]["branch"],
        mine["body_palace"]["branch"],
        mine["five_element_bureau"]["name"],
        project(mine["twelve_palaces"]),
    )
    b = (
        other["life_palace_branch"],
        other["body_palace_branch"],
        other["five_element_bureau"],
        project(other["palaces"]),
    )
    return dict(
        day=str(d),
        hour=h,
        sex=sex,
        scope=a[:3],
        match=a == b,
        difference=None if a == b else (a, b),
    )


def compare_yijing(mark):
    digits = [int(x) for x in mark]
    oracle = (
        Najia(0)
        .compile(params=[1 if x else 2 for x in digits], date="2000-01-01 09:00:00")
        .data
    )
    stem = oracle["lunar"]["gz"]["day"][0]
    item = run(
        "易经",
        **{str(n + 1): "223" if x else "233" for n, x in enumerate(digits)},
        stem=stem,
    )
    mechanical = item["results"][0]["module_results"]["yijing"]["result"]
    mine = item["requests"][1]["input_snapshot"]["adapter_results"][0]["output"][
        "primary"
    ]
    short = mechanical["base_hexagram"]["name"]
    # Pure doubled trigrams have long names such as 坤为地. The trigram
    # name is the prefix there, but a suffix in compounds such as 雷水解.
    short_matches = (
        mine["name"].startswith(short + "为")
        if mark[:3] == mark[3:]
        else mine["name"].endswith(short)
    )
    checks = dict(
        bits=mark == mine["bits"] == oracle["mark"],
        full_name=mine["name"] == oracle["name"],
        short_name=short_matches,
        palace=mine["palace"] == oracle["gong"],
        najia=[y["najia"] for y in mine["lines"]] == list(get_najia(mark)),
        liuqin=[y["liuqin"] for y in mine["lines"]] == list(oracle["qin6"]),
        liushen=[y["liushen"] for y in mine["lines"]] == list(oracle["god6"]),
        shiying=(mine["shi_position"], mine["ying_position"])
        == tuple(oracle["shiy"][:2]),
    )
    return dict(
        bits=mark,
        title=mine["name"],
        short=short,
        other=oracle["name"],
        mismatches=[k for k, v in checks.items() if not v],
    )


def main():
    versions = {
        name: version(name)
        for name in ["sxtwl", "lunar-python", "najia", "astronomy-engine", "tzdata"]
    }
    assert (
        versions["sxtwl"] == "2.0.7"
        and versions["lunar-python"] == "1.4.8"
        and versions["najia"] == "2.0.1"
    )
    solar = [
        bazi(date(y, m, 15), t)
        for y in (1980, 2000, 2010, 2024, 2025, 2026)
        for m in range(1, 13)
        for t in ("00:30", "12:30", "22:30")
    ]
    boundaries = [
        bazi(date(2024, 2, 4), t) for t in ("16:25", "16:26", "16:27", "16:28", "16:29")
    ]
    midnight = [
        bazi(date(2000, 2, 5) + timedelta(days=i), t)
        for i, t in [(0, "22:59"), (0, "23:00"), (0, "23:59"), (1, "00:00")]
    ]
    zw = [
        compare_ziwei(d, h, sex)
        for d, sex in [
            (date(2000, 2, 5), "male"),
            (date(2024, 6, 15), "female"),
            (date(1995, 3, 9), "female"),
        ]
        for h in range(12)
    ]
    yi = [compare_yijing(f"{n:06b}") for n in range(64)]
    lunar = []
    for y in range(1980, 2031):
        for m in range(1, 13):
            for dd in (1, 15, 28):
                ref = sxtwl.fromSolar(y, m, dd)
                a = Solar.fromYmd(y, m, dd).getLunar()
                src = (a.getYear(), abs(a.getMonth()), a.getDay(), a.getMonth() < 0)
                dst = (
                    ref.getLunarYear(),
                    ref.getLunarMonth(),
                    ref.getLunarDay(),
                    ref.isLunarLeap(),
                )
                if src != dst:
                    lunar.append([str(date(y, m, dd)), src, dst])
    for dt, h in [("2024-03-10", "02:30"), ("2024-11-03", "01:30")]:
        try:
            civil(date.fromisoformat(dt), h, time_zone("America/New_York"))
        except InputError:
            pass
        else:
            raise AssertionError("DST was guessed")
    jd = sxtwl.JD2DD(sxtwl.fromSolar(2024, 2, 4).getJieQiJD())
    report = dict(
        versions=versions,
        synthetic_as_of=AS_OF,
        bazi_regular=solar,
        bazi_term=boundaries,
        bazi_midnight=midnight,
        lichun_sxtwl=f"{int(jd.h)}:{int(jd.m)}:{jd.s:.3f}",
        lichun_lunar=Solar.fromYmd(2024, 2, 4)
        .getLunar()
        .getJieQiTable()["立春"]
        .toYmdHms(),
        ziwei=zw,
        yijing=yi,
        lunar_sample_size=51 * 12 * 3,
        lunar_discrepancies=lunar,
    )
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
