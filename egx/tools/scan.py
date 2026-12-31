#!/usr/bin/env python3
"""Rank a whole list of stocks for tomorrow: who is ready, who is about to be.

Usage:
  python3 egx/tools/scan.py closes.txt [--catalysts SYM,SYM] [--held SYM,SYM]

closes.txt has one stock per line: SYMBOL close1 close2 ... (oldest first, last = latest close).
Build it from Telda get_price_history (about 60 days per stock).

Groups, best first:
  READY      VALID setup: price inside or near the entry zone, rr >= 2.
  BREAKOUT   higher lows right under a ceiling, rr >= 1.5 after the break. Pre-place a buy
             stop-limit just above the ceiling, so it buys only if the break happens.
  PULLBACK   WAIT: valid setup but price ran above the zone. Limit buy in the zone.
  BOUNCE     VALID on paper, but lower lows and a falling month: a counter-trend bet on
             yesterday's low holding. This is how the 16 Dec SWDY/CEFM buys lost. Smallest size, or skip.
  (rest)     no setup: not listed.
A fresh catalyst (earnings, disclosure) moves a stock up its group; mark them with --catalysts.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from levels import analyze, swings  # noqa: E402


def trend(closes):
    m1 = (closes[-1] / closes[0] - 1) * 100
    d5 = (closes[-1] / closes[-6] - 1) * 100 if len(closes) > 6 else 0.0
    return m1, d5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("closes")
    ap.add_argument("--catalysts", default="", help="symbols with fresh bullish news")
    ap.add_argument("--held", default="", help="symbols the user already holds")
    ap.add_argument("--min-breakout-rr", type=float, default=1.5)
    args = ap.parse_args()
    cats = {s for s in args.catalysts.upper().split(",") if s}
    held = {s for s in args.held.upper().split(",") if s}

    rows = []
    for line in open(args.closes):
        p = line.split()
        if len(p) < 8:
            continue
        sym, closes = p[0], [float(x) for x in p[1:]]
        if max(closes) == min(closes):
            continue  # no trading
        a = analyze(closes)
        m1, d5 = trend(closes)
        tag = ("*" if sym in cats else "") + ("H" if sym in held else "")
        lows = swings(closes, 2, min)
        falling = len(lows) >= 2 and lows[-1] < lows[-2] and m1 < -5
        if a["verdict"] == "VALID" and falling:
            rows.append((3, -a["rr"], sym, tag, m1, d5,
                         "BOUNCE    buy %.4g-%.4g  stop %.4g  target %.4g  rr %.1f  (lower lows)"
                         % (a["entry_lo"], a["entry_hi"], a["stop"], a["target"], a["rr"])))
        elif a["verdict"] == "VALID":
            rows.append((0, -a["rr"], sym, tag, m1, d5,
                         "READY     buy %.4g-%.4g  stop %.4g  target %.4g  rr %.1f"
                         % (a["entry_lo"], a["entry_hi"], a["stop"], a["target"], a["rr"])))
        elif a.get("breakout") and a["breakout"]["rr"] >= args.min_breakout_rr:
            b = a["breakout"]
            rows.append((1, -b["rr"], sym, tag, m1, d5,
                         "BREAKOUT  close > %.4g -> buy ~%.4g  stop %.4g  target %.4g  rr %.1f"
                         % (b["trigger"], b["entry"], b["stop"], b["target"], b["rr"])))
        elif a["verdict"] == "WAIT":
            rows.append((2, -a["rr"], sym, tag, m1, d5,
                         "PULLBACK  limit %.4g-%.4g  stop %.4g  target %.4g  rr %.1f"
                         % (a["entry_lo"], a["entry_hi"], a["stop"], a["target"], a["rr"])))
    # catalysts first inside each group
    rows.sort(key=lambda r: (r[0], "*" not in r[3], r[1]))
    print("%-6s %-3s %6s %6s  %s" % ("sym", "tag", "1m%", "5d%", "plan"))
    for r in rows:
        print("%-6s %-3s %6.1f %6.1f  %s" % (r[2], r[3], r[4], r[5], r[6]))
    print("\n* fresh catalyst   H already held   %d of the list have a plan" % len(rows))


if __name__ == "__main__":
    main()
