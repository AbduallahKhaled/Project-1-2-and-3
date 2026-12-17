#!/usr/bin/env python3
"""Support/resistance, entry zone, stop and target from daily closes.

Usage:
  python3 egx/tools/levels.py history.json [--price P] [--upper U] [--lower L]

history.json is the raw output of Telda get_price_history, or a JSON list of closes.
"""
import argparse
import json
import sys


def load_closes(path):
    with open(path) as f:
        data = json.load(f)
    if isinstance(data, list):
        return [float(x) for x in data]
    return [float(p["price"]["value"]) for p in data["prices"]]


def swings(closes, k, pick):
    # Right edge may be truncated so a fresh low still counts; the last close (today) never does.
    out = []
    for i in range(k, len(closes) - 1):
        window = closes[i - k:i + k + 1]
        if closes[i] == pick(window):
            out.append(closes[i])
    return out


def dedupe(levels, tol=0.005):
    out = []
    for lv in sorted(levels):
        if not out or abs(lv - out[-1]) / out[-1] > tol:
            out.append(lv)
    return out


def breakout_watch(closes, k, price, avg_move, resistances, upper):
    """A SKIP right under a ceiling can still be a buy after the ceiling breaks.

    Needs higher lows (the last swing low above the one before) and a ceiling
    within two avg moves. The trigger is a close above that ceiling. The stop goes
    under the latest swing low, and the target is the next ceiling, or the window high.
    """
    lows_seq = swings(closes, k, min)
    if len(lows_seq) < 2 or lows_seq[-1] <= lows_seq[-2] or not resistances:
        return
    r1 = resistances[0]
    if (r1 - price) / price > 2 * avg_move:
        return
    nxt = [r for r in resistances if r > r1 * (1 + avg_move)]
    target = nxt[0] if nxt else max(closes)
    if upper is not None:
        target = min(target, upper)
    stop = lows_seq[-1] * (1 - avg_move / 2)
    entry = r1 * (1 + avg_move / 2)
    if target <= entry:
        print("BREAKOUT WATCH   higher lows under %.4g, but no room above it in this window: fetch longer history" % r1)
        return
    rr = (target - entry) / (entry - stop) if entry > stop else 0.0
    print("BREAKOUT WATCH   higher lows %.4g -> %.4g, ceiling %.4g just above" % (lows_seq[-2], lows_seq[-1], r1))
    print("                 trigger: close above %.4g; buy near %.4g, stop %.4g, target %.4g, rr %.2f"
          % (r1, entry, stop, target, rr))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("history")
    ap.add_argument("--price", type=float, help="current price; default last close")
    ap.add_argument("--upper", type=float, help="today's upper price limit")
    ap.add_argument("--lower", type=float, help="today's lower price limit")
    ap.add_argument("--k", type=int, default=2, help="swing window half-width in days")
    args = ap.parse_args()

    closes = load_closes(args.history)
    if len(closes) < 2 * args.k + 2:
        sys.exit("not enough history: need at least %d closes" % (2 * args.k + 2))
    price = args.price if args.price is not None else closes[-1]

    moves = [abs(b - a) / a for a, b in zip(closes, closes[1:])]
    avg_move = sum(moves) / len(moves)

    lows = dedupe(swings(closes, args.k, min))
    highs = dedupe(swings(closes, args.k, max))
    supports = sorted([x for x in lows if x < price], reverse=True)
    resistances = sorted([x for x in highs if x > price])

    print("price            %.4g" % price)
    print("window           %d closes, low %.4g, high %.4g" % (len(closes), min(closes), max(closes)))
    print("avg daily move   %.2f%%" % (avg_move * 100))
    print("supports         %s" % (", ".join("%.4g" % s for s in supports[:3]) or "none below price"))
    print("resistances      %s" % (", ".join("%.4g" % r for r in resistances[:3]) or "none above price"))

    if not supports:
        print("VERDICT          NO SETUP: no swing low below price, nothing to place a stop under")
        return

    s1 = supports[0]
    entry_lo, entry_hi = s1, s1 * (1 + avg_move)
    entry_mid = (entry_lo + entry_hi) / 2
    stop = s1 * (1 - avg_move)

    if resistances:
        target, target_src = resistances[0], "nearest swing high"
    elif max(closes) > price:
        target, target_src = max(closes), "window high"
    else:
        target, target_src = None, None

    if target is not None and args.upper is not None and target > args.upper:
        target_src += ", capped at today's upper limit"
        target = args.upper
    if args.lower is not None and stop < args.lower:
        stop = args.lower

    print("entry zone       %.4g - %.4g" % (entry_lo, entry_hi))
    print("stop             %.4g (one avg daily move under support)" % stop)

    if target is None:
        print("target           none: price at window high, no overhead level to aim at")
        print("VERDICT          NO SETUP: target unknown, reward cannot be measured")
        return

    print("target           %.4g (%s)" % (target, target_src))
    risk = entry_mid - stop
    reward = target - entry_mid
    rr = reward / risk if risk > 0 else 0.0
    print("risk/reward      %.2f (reward %.4g / risk %.4g per share, from entry mid)" % (rr, reward, risk))

    extended = price > entry_hi * (1 + avg_move)
    if extended:
        print("EXTENDED         price is more than one avg move above the entry zone: do not chase")
    if rr < 2:
        print("VERDICT          SKIP: risk/reward under 2")
        breakout_watch(closes, args.k, price, avg_move, resistances, args.upper)
    elif extended:
        print("VERDICT          WAIT: setup valid, buy only inside the entry zone")
    else:
        print("VERDICT          VALID: limit buy inside entry zone, stop and target as above")


if __name__ == "__main__":
    main()
