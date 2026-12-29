"""V1 golden from the 3cccaa5 application, with a separate V1.1 golden."""

import json
from pathlib import Path
from copy import deepcopy
import unittest

from sanji_engine.public import execute, replay, inspect_ruleset

FIXTURE = json.loads(
    (Path(__file__).parent / "neutral.json").read_text(encoding="utf-8")
)


def request(version, direction="neutral"):
    q = deepcopy(FIXTURE["request"])
    q["ruleset_bundle_id"] = "life-trend-research-v" + version
    q["input_snapshot"]["factors"][0]["direction"] = direction
    return q


def domain(r):
    return r["module_results"]["life-chart"]["result"]


class NeutralTests(unittest.TestCase):
    def test_six_goldens_and_replay(self):
        for version, expected in [
            ("1.0.0", (784, -784, -784)),
            ("1.1.0", (784, 0, -784)),
        ]:
            for direction, close in zip(
                ("supports", "neutral", "counters"), expected, strict=True
            ):
                with self.subTest(version=version, direction=direction):
                    q = request(version, direction)
                    rules = inspect_ruleset(q["ruleset_bundle_id"])
                    self.assertEqual("UNCONFIRMED", rules["review_status"])
                    self.assertFalse(rules["production_activatable"])
                    r = execute(q)
                    self.assertEqual(
                        FIXTURE["goldens"][version][direction], r["output_hash"]
                    )
                    self.assertEqual(r, execute(q))
                    self.assertEqual(r, replay(r["replay_manifest"], q))
                    d = domain(r)
                    self.assertEqual(
                        "life-trend-rules/" + version, d["ruleset_version"]
                    )
                    b = d["buckets"][0]
                    self.assertEqual(
                        {
                            "open": 0,
                            "high": max(close, 0),
                            "low": min(0, close),
                            "close": close,
                        },
                        b["candle"],
                    )
                    if direction == "neutral":
                        self.assertEqual(
                            (0, 0), (b["support_count"], b["counter_count"])
                        )
                    if version == "1.1.0":
                        self.assertEqual(d["ruleset_hash"], rules["ruleset_hash"])

    def test_mixed_neutral_preserves_coverage_and_direction(self):
        q = request("1.1.0", "supports")
        snap = q["input_snapshot"]
        neutral = request("1.1.0")["input_snapshot"]["factors"][0]
        for key in (
            "factor_id",
            "source_record_id",
            "independence_group",
            "shared_source_group",
        ):
            neutral[key] = "second"
        snap["factors"].append(neutral)
        current = domain(execute(q))
        self.assertEqual(784, current["buckets"][0]["candle"]["close"])
        self.assertEqual(2, len(current["effective_factor_ids"]))
        self.assertFalse(
            any(f["factor_kind"] == "projection" for f in current["factors"])
        )
        self.assertEqual(1, current["buckets"][0]["support_count"])
        snap["factors"].reverse()
        self.assertEqual(current, domain(execute(q)))

    def test_no_silent_cross_version_replay(self):
        r = execute(request("1.0.0"))
        with self.assertRaises(Exception) as exc:
            replay(r["replay_manifest"], request("1.1.0"))
        self.assertIsNotNone(getattr(exc.exception, "code", None))
