"""Summarize a real board benchmark log and/or filled acceptance CSV."""
import argparse
import csv
import json
from pathlib import Path
import re
import statistics


def stats_us(values):
    values = sorted(values)
    if not values or min(values) < 0:
        raise ValueError("Timing data must contain nonnegative samples.")
    index = (len(values) - 1) * .95
    low = int(index)
    p95 = values[low] + (values[min(low + 1, len(values) - 1)] - values[low]) * (index - low)
    return {"n": len(values), "p50_ms": statistics.median(values) / 1000, "p95_ms": p95 / 1000}


def benchmark(path):
    pattern = r"\bBENCH,(\d+),(\d+),(\d+),(\d+),(\d+)\b"
    rows = [tuple(map(int, row)) for row in re.findall(pattern, path.read_text(encoding="utf-8-sig", errors="replace"))]
    if [r[0] for r in rows] != list(range(1, 101)):
        raise ValueError("Save one full bench run containing rounds 1 through 100.")
    return {"single_invoke": stats_us([t for r in rows for t in r[1:4]]),
            "three_rois": stats_us([r[4] for r in rows])}


def expected_status(actual, target):
    if actual not in {"empty", "washer", "nut", "screw"}:
        raise ValueError(f"Unexpected formal test label: {actual}")
    return "OK" if actual == target else "MISSING" if actual == "empty" else "WRONG"


def acceptance(path):
    with path.open(newline="", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    ids = {row["trial_id"] for row in rows}
    if not rows or len(ids) != len(rows) or "" in ids:
        raise ValueError("Supply completed trials with unique IDs.")
    correct = false_ok = bad = recheck = 0
    times = []
    for r in rows:
        truth = [expected_status(r[f"actual_{slot}"], target)
                 for slot, target in zip("abc", ("washer", "nut", "screw"))]
        observed = [r[f"device_{slot}_status"] for slot in "abc"]
        if not set(observed) <= {"OK", "MISSING", "WRONG", "UNKNOWN"}:
            raise ValueError(f"Invalid slot status: {r['trial_id']}")
        actual_tray = r["device_tray"]
        combined = "RECHECK" if "UNKNOWN" in observed else "OK" if observed == ["OK"] * 3 else "NG"
        if actual_tray != combined:
            raise ValueError(f"Device tray and slot states disagree: {r['trial_id']}")
        target_tray = "OK" if truth == ["OK"] * 3 else "NG"
        correct += observed == truth and actual_tray == target_tray
        bad += target_tray == "NG"
        false_ok += target_tray == "NG" and actual_tray == "OK"
        recheck += actual_tray == "RECHECK"
        times.append(int(r["latency_us"]))
    return {"trials": len(rows), "fully_correct": correct, "known_bad": bad,
            "false_accept": false_ok, "recheck": recheck, "end_to_end": stats_us(times)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bench", type=Path)
    parser.add_argument("--trials", type=Path)
    args = parser.parse_args()
    if not args.bench and not args.trials:
        parser.error("provide --bench or --trials")
    report = {}
    if args.bench:
        report["benchmark"] = benchmark(args.bench)
    if args.trials:
        report["acceptance"] = acceptance(args.trials)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
