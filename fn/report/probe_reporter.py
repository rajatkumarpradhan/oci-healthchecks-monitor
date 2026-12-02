"""Probe-results reporter (dependency-free).

Grades a JSON document of OCI Health Checks probe samples: availability
percentage, p50/p95 latency, per-vantage-point breakdown. Pure standard
library so it runs anywhere; input is a JSON array of probe samples, each
{"target": str, "vantage_point": str, "ok": bool, "latency_ms": number}.

NOTE: this tool does not call OCI. It grades whatever JSON you feed it. The
bundled sample file is simulated, hand-written data, clearly labeled.
"""

import json
import sys

REQUIRED_FIELDS = ("target", "vantage_point", "ok", "latency_ms")


def normalize_sample(sample):
    """Validate one probe sample and return a normalized dict."""
    if not isinstance(sample, dict):
        raise ValueError("sample must be a JSON object")
    missing = [f for f in REQUIRED_FIELDS if f not in sample]
    if missing:
        raise ValueError("missing fields: %s" % ", ".join(missing))
    ok = sample["ok"]
    if not isinstance(ok, bool):
        raise ValueError("ok must be a boolean")
    latency = sample["latency_ms"]
    if isinstance(latency, bool) or not isinstance(latency, (int, float)):
        raise ValueError("latency_ms must be a number")
    if latency < 0:
        raise ValueError("latency_ms cannot be negative")
    target = str(sample["target"])
    vantage = str(sample["vantage_point"])
    if not target or not vantage:
        raise ValueError("target and vantage_point cannot be empty")
    return {"target": target, "vantage_point": vantage, "ok": ok, "latency_ms": float(latency)}


def percentile(values, pct):
    """Nearest-rank percentile of a sorted list."""
    if not values:
        raise ValueError("percentile of empty list")
    values = sorted(values)
    rank = max(1, -(-pct * len(values) // 100))
    return values[int(rank) - 1]


def summarize(samples):
    """Aggregate normalized samples into a summary dict."""
    if not samples:
        raise ValueError("no samples to summarize")
    total = len(samples)
    ok_count = sum(1 for s in samples if s["ok"])
    latencies = [s["latency_ms"] for s in samples if s["ok"]]
    availability_pct = round(100.0 * ok_count / total, 2)
    summary = {
        "samples": total,
        "ok": ok_count,
        "availability_pct": availability_pct,
        "p50_latency_ms": percentile(latencies, 50) if latencies else None,
        "p95_latency_ms": percentile(latencies, 95) if latencies else None,
    }
    return summary


def grade(summary, availability_goal=99.0, p95_goal_ms=1000):
    """Pass/fail grade against availability and latency goals."""
    problems = []
    if summary["availability_pct"] < availability_goal:
        problems.append(
            "availability %.2f%% below goal %.2f%%"
            % (summary["availability_pct"], availability_goal)
        )
    p95 = summary["p95_latency_ms"]
    if p95 is None:
        problems.append("no successful probes; latency cannot be measured")
    elif p95 > p95_goal_ms:
        problems.append("p95 latency %.0f ms above goal %d ms" % (p95, p95_goal_ms))
    return "pass" if not problems else "fail", problems


def by_vantage_point(samples):
    """Per-vantage-point availability, keyed by vantage point name."""
    buckets = {}
    for s in samples:
        buckets.setdefault(s["vantage_point"], []).append(s)
    return {name: summarize(group)["availability_pct"] for name, group in sorted(buckets.items())}


def handle(raw):
    """Entry point: raw JSON array of samples -> result dict."""
    try:
        payload = json.loads(raw)
    except (TypeError, ValueError):
        return {"ok": False, "error": "invalid JSON"}
    if not isinstance(payload, list):
        return {"ok": False, "error": "payload must be a JSON array"}
    # Annotation rows (e.g. a "_comment" marker in bundled samples) are skipped.
    payload = [s for s in payload if not (isinstance(s, dict) and "_comment" in s)]
    try:
        samples = [normalize_sample(s) for s in payload]
        summary = summarize(samples)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    verdict, problems = grade(summary)
    return {
        "ok": True,
        "verdict": verdict,
        "problems": problems,
        "summary": summary,
        "by_vantage_point": by_vantage_point(samples),
    }


if __name__ == "__main__":
    data = sys.stdin.read()
    print(json.dumps(handle(data), indent=2, sort_keys=True))
