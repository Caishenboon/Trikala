"""Check mechanical boundaries and the limited scope of each traditional profile."""

import json
from pathlib import Path
from datetime import date, timedelta
import unittest
from solo.analysis import (
    calculate,
    comparison,
    lunar_reference,
    verify,
    InputError,
    time_zone,
    civil,
    check_unknown_time,
)
from solo.calendar_view import calendar_day, phugpa, START, END, TABLE
from .test_book import V1


class CivilDates(unittest.TestCase):
    def test_calendar_six_independent_dates_and_zero_extrapolation(self):
        for day, m, n in [
            ("2024-02-10", 1, 1),
            ("2024-05-23", 4, 15),
            ("2025-02-28", 1, 1),
            ("2025-03-14", 1, 15),
            ("2026-02-18", 1, 1),
            ("2026-03-03", 1, 15),
        ]:
            t = calendar_day(day)["phugpa"]
            self.assertEqual((m, n, False), (t["month"], t["number"], t["leap"]))
        self.assertIsNone(phugpa(START - timedelta(days=1)))
        self.assertIsNone(phugpa(END + timedelta(days=1)))
        self.assertIsNotNone(phugpa(START))
        self.assertIsNotNone(phugpa(END))
        self.assertEqual(25933 * 4, len(TABLE))
        self.assertTrue(calendar_day("2024-07-06")["phugpa"]["leap"])
        self.assertTrue(calendar_day("2024-05-23")["chinese"].endswith("四月十六"))

    def test_all_duplicated_tibetan_days(self):
        first = second = 0
        prev = None
        for i in range((END - START).days + 1):
            current = phugpa(START + timedelta(days=i))
            first += current["first"]
            second += current["second"]
            if current["second"]:
                self.assertTrue(prev["first"])
                for k in ("cycle", "year", "month", "leap", "number"):
                    self.assertEqual(prev[k], current[k])
            prev = current
        self.assertEqual((578, 578), (first, second))

    def test_lunar_reference_ranges_and_zone(self):
        for day, required in [
            ("2000-02-05", (2000, 1, False, 1)),
            ("2023-03-22", (2023, 2, True, 1)),
            ("2024-02-09", (2023, 12, False, 30)),
        ]:
            v = lunar_reference(day, "23:10", "Asia/Shanghai")
            self.assertEqual(
                required, tuple(v[k] for k in ("year", "month", "leap", "lunar"))
            )
            self.assertEqual(0, v["hour"])
        for d, z in [
            ("2024-02-09", "Europe/Paris"),
            ("1900-12-31", "Asia/Shanghai"),
            ("2100-01-01", "Asia/Shanghai"),
        ]:
            with self.assertRaises(InputError):
                lunar_reference(d, "12:00", z)

    def test_dst_gap_fold_and_unknown_zone(self):
        zone = time_zone("America/New_York")
        for day, hour, msg in [
            ("2024-03-10", "02:30", "不存在"),
            ("2024-11-03", "01:30", "两种可能"),
        ]:
            with self.assertRaisesRegex(InputError, msg):
                civil(date.fromisoformat(day), hour, zone)
            with self.assertRaisesRegex(InputError, "时差发生变化"):
                check_unknown_time(dict(day=day, zone=zone.key))
        self.assertEqual(
            timedelta(hours=-4), civil(date(2024, 3, 10), "03:00", zone).utcoffset()
        )
        with self.assertRaises(InputError):
            time_zone("not/a-zone")

    def test_public_term_boundary_and_sect_differences(self):
        x = V1[2]
        for day, t, first, second, changed in [
            ("2024-02-04", "16:26", "癸卯 乙丑", "癸卯 乙丑", []),
            ("2024-02-04", "16:27", "甲辰 丙寅", "癸卯 乙丑", ["年", "月"]),
            ("2024-02-04", "16:28", "甲辰 丙寅", "甲辰 丙寅", []),
            ("2000-02-05", "23:00", "庚辰 戊寅", "庚辰 戊寅", ["时"]),
        ]:
            d = dict(x["data"], day=day, clock=t)
            item = calculate(d, [], x["stamp"])
            verify(item)
            c = comparison(d, item)
            self.assertEqual(first.split(), c["native"][:2])
            self.assertEqual(second.split(), c["pillars"][:2])
            self.assertEqual(changed, c["different"])
        self.assertEqual(("壬子", "甲子"), (c["native"][-1], c["pillars"][-1]))

    def test_unknown_time_is_not_continuous_coverage(self):
        x = V1[2]
        d = dict(x["data"], clock="", day="2024-02-04")
        item = calculate(d, [], x["stamp"])
        verify(item)
        self.assertIsNone(comparison(d, item))
        r = item["results"][0]["module_results"]["bazi"]["result"]
        self.assertEqual(13, r["candidate_count"])
        interval = r["candidates"][8]
        self.assertEqual(
            "15:00:00", interval["unknown_time_interval"]["start_local_inclusive"]
        )
        self.assertTrue(
            interval["pillars"]["month"]["next_jie"]["wall_datetime"].startswith(
                "2024-02-04T16:26"
            )
        )
        self.assertEqual("癸卯", interval["pillars"]["year"]["ganzhi"])

    def test_verified_reference_and_unverified_manual_input(self):
        x = V1[3]
        d = dict(x["data"], conversion="reference", confirmed="on")
        item = calculate(d, [], x["stamp"])
        verify(item)
        z = item["results"][0]["module_results"]["ziwei"]["result"]
        self.assertEqual(
            ("寅", "寅", "土五局"),
            (
                z["life_palace"]["branch"],
                z["body_palace"]["branch"],
                z["five_element_bureau"]["name"],
            ),
        )
        self.assertEqual(12, len(z["twelve_palaces"]))
        self.assertEqual(14, sum(len(p["major_stars"]) for p in z["twelve_palaces"]))
        for change in [
            dict(confirmed=""),
            dict(lunar="2"),
            dict(leap="on"),
            dict(hour="4"),
            dict(zone="UTC"),
            dict(year="2001"),
            dict(conversion="manual", hour="3"),
        ]:
            with self.assertRaises(InputError):
                calculate(dict(d, **change), [], x["stamp"])

    def test_three_coins_and_najia_are_separate(self):
        x = V1[4]
        item = calculate(x["data"], [], x["stamp"])
        y = item["results"][0]["module_results"]["yijing"]["result"]
        self.assertEqual([6, 7, 8, 9, 6, 8], [v["sum"] for v in y["lines"]])
        self.assertEqual([1, 4, 5], y["moving_lines"])
        self.assertEqual(
            ("解", "节"),
            (y["base_hexagram"]["name"], y["transformed_hexagram"]["name"]),
        )
        lines = item["requests"][1]["input_snapshot"]["adapter_results"][0]["output"][
            "primary"
        ]["lines"]
        self.assertEqual([2, 5], [v["position"] for v in lines if v["shiying"]])
        self.assertEqual("戊寅", lines[0]["najia"])
        simple = calculate(dict(x["data"], stem=""), [], x["stamp"])
        self.assertEqual([item["results"][0]], simple["results"])
        for change in [{"1": "111"}, {"6": "2"}, {"stem": "甲乙"}]:
            with self.assertRaises(InputError):
                calculate(dict(x["data"], **change), [], x["stamp"])

    def test_public_ziwei_volume_two_examples_do_not_authorize_other_leap_schools(self):
        # Ziwei Doushu Quanshu II, 安身命例. See research/ALGORITHMS.md.
        def chart(day, hour):
            ref = lunar_reference(day, f"{hour * 2:02}:30", "Asia/Shanghai")
            d = dict(
                V1[3]["data"],
                year=str(ref["year"]),
                month=str(ref["month"]),
                lunar=str(ref["lunar"]),
                hour=str(hour),
                legal=ref["legal"],
                conversion="reference",
                confirmed="on",
            )
            if ref["leap"]:
                d["leap"] = "on"
            item = calculate(d, [], V1[3]["stamp"])
            verify(item)
            return item["results"][0]["module_results"]["ziwei"]["result"]

        for h, life, body in [(0, "寅", "寅"), (1, "丑", "卯"), (2, "子", "辰")]:
            z = chart("2024-02-10", h)
            self.assertEqual(
                (life, body), (z["life_palace"]["branch"], z["body_palace"]["branch"])
            )
        z = chart("2024-02-10", 0)
        self.assertEqual("丙寅", z["twelve_palaces"][0]["ganzhi"])
        self.assertEqual("火六局", z["five_element_bureau"]["name"])
        self.assertEqual(
            ["酉"],
            [p["branch"] for p in z["twelve_palaces"] if "紫微" in p["major_stars"]],
        )
        # Our frozen same-month policy really does differ from next-month counting.
        self.assertEqual("卯", chart("2023-03-22", 0)["life_palace"]["branch"])
