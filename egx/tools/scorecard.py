#!/usr/bin/env python3
"""Hit rate of logged predictions, by call type and confidence.

Usage: python3 egx/tools/scorecard.py [egx/predictions.csv]
"""
import csv
import sys
from collections import defaultdict

MIN_GRADED = 20


def rate(rows):
    hits = sum(1 for r in rows if r["result"] == "hit")
    return hits, len(rows)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "egx/predictions.csv"
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))

    graded = [r for r in rows if r["result"] in ("hit", "miss")]
    provisional = [r for r in rows if r["result"].startswith("provisional")]
    pending = [r for r in rows if r["result"] == "pending"]

    print("logged %d | graded %d | provisional %d | pending %d" % (
        len(rows), len(graded), len(provisional), len(pending)))

    groups = defaultdict(list)
    for r in graded:
        groups[(r["call_type"], r["confidence"])].append(r)
    for (ctype, conf), grp in sorted(groups.items()):
        hits, n = rate(grp)
        print("  %-12s %-6s %2d/%-2d  %5.1f%%" % (ctype, conf, hits, n, 100.0 * hits / n))

    if graded:
        hits, n = rate(graded)
        print("overall %d/%d = %.1f%%" % (hits, n, 100.0 * hits / n))
    if len(graded) < MIN_GRADED:
        print("GATE: %d graded calls, need %d. Treat every call as untested. No real-money sizing." % (
            len(graded), MIN_GRADED))
    else:
        print("GATE: sample big enough to compare against baseline (see egx-track-record skill).")


if __name__ == "__main__":
    main()
