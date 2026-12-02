import json
import unittest

from fn.report.probe_reporter import (
    by_vantage_point,
    grade,
    handle,
    normalize_sample,
    percentile,
    summarize,
)

S1 = {"target": "https://app.example.com/health", "vantage_point": "aws-iad", "ok": True, "latency_ms": 100}
S2 = {"target": "https://app.example.com/health", "vantage_point": "aws-lhr", "ok": True, "latency_ms": 200}
S3 = {"target": "https://app.example.com/health", "vantage_point": "gcp-asia-east1", "ok": False, "latency_ms": 5000}


class TestNormalize(unittest.TestCase):
    def test_good_sample(self):
        s = normalize_sample(dict(S1))
        self.assertTrue(s["ok"])
        self.assertEqual(s["latency_ms"], 100.0)

    def test_missing_field_rejected(self):
        with self.assertRaises(ValueError):
            normalize_sample({"target": "x"})

    def test_non_dict_rejected(self):
        with self.assertRaises(ValueError):
            normalize_sample(["x"])

    def test_ok_must_be_bool(self):
        with self.assertRaises(ValueError):
            normalize_sample({**S1, "ok": 1})

    def test_latency_must_be_number(self):
        with self.assertRaises(ValueError):
            normalize_sample({**S1, "latency_ms": "fast"})

    def test_latency_cannot_be_negative(self):
        with self.assertRaises(ValueError):
            normalize_sample({**S1, "latency_ms": -1})

    def test_bool_latency_rejected(self):
        with self.assertRaises(ValueError):
            normalize_sample({**S1, "latency_ms": True})

    def test_empty_target_rejected(self):
        with self.assertRaises(ValueError):
            normalize_sample({**S1, "target": ""})


class TestStats(unittest.TestCase):
    def test_percentile(self):
        self.assertEqual(percentile([100, 200, 300], 50), 200)
        self.assertEqual(percentile([100, 200, 300], 95), 300)

    def test_percentile_empty(self):
        with self.assertRaises(ValueError):
            percentile([], 50)

    def test_summarize(self):
        out = summarize([normalize_sample(dict(s)) for s in (S1, S2, S3)])
        self.assertEqual(out["samples"], 3)
        self.assertEqual(out["ok"], 2)
        self.assertAlmostEqual(out["availability_pct"], 66.67, places=2)
        self.assertEqual(out["p50_latency_ms"], 100.0)
        self.assertEqual(out["p95_latency_ms"], 200.0)

    def test_summarize_empty(self):
        with self.assertRaises(ValueError):
            summarize([])

    def test_grade_pass(self):
        verdict, problems = grade({"availability_pct": 100.0, "p95_latency_ms": 300})
        self.assertEqual(verdict, "pass")
        self.assertEqual(problems, [])

    def test_grade_low_availability(self):
        verdict, problems = grade({"availability_pct": 66.67, "p95_latency_ms": 200})
        self.assertEqual(verdict, "fail")
        self.assertTrue(any("availability" in p for p in problems))

    def test_grade_high_latency(self):
        verdict, problems = grade({"availability_pct": 100.0, "p95_latency_ms": 5000})
        self.assertEqual(verdict, "fail")
        self.assertTrue(any("p95" in p for p in problems))

    def test_grade_no_successes(self):
        verdict, problems = grade({"availability_pct": 0.0, "p95_latency_ms": None})
        self.assertEqual(verdict, "fail")
        self.assertTrue(any("no successful" in p for p in problems))

    def test_by_vantage_point(self):
        out = by_vantage_point([normalize_sample(dict(s)) for s in (S1, S2, S3)])
        self.assertEqual(out["aws-iad"], 100.0)
        self.assertEqual(out["gcp-asia-east1"], 0.0)


class TestHandle(unittest.TestCase):
    def test_handle_good(self):
        out = handle(json.dumps([S1, S2]))
        self.assertTrue(out["ok"])
        self.assertEqual(out["verdict"], "pass")

    def test_handle_flags_bad(self):
        out = handle(json.dumps([S1, S3, S3]))
        self.assertTrue(out["ok"])
        self.assertEqual(out["verdict"], "fail")

    def test_handle_invalid_json(self):
        self.assertFalse(handle("[oops")["ok"])

    def test_handle_non_array(self):
        self.assertFalse(handle(json.dumps({"a": 1}))["ok"])

    def test_handle_skips_comment_rows(self):
        out = handle(json.dumps([{"_comment": "SIMULATED"}, S1, S2]))
        self.assertTrue(out["ok"])
        self.assertEqual(out["summary"]["samples"], 2)

    def test_handle_bad_sample(self):
        out = handle(json.dumps([{"target": "x"}]))
        self.assertFalse(out["ok"])
        self.assertIn("missing fields", out["error"])


if __name__ == "__main__":
    unittest.main()
