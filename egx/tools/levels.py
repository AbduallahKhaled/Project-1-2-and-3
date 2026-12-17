#!/usr/bin/env python3
"""Support/resistance, entry zone, stop and target from daily closes.

Usage:
  python3 egx/tools/levels.py history.json [--price P] [--upper U] [--lower L]

history.json is the raw output of Telda get_price_history, or a JSON list of closes.
analyze() is also imported by scan.py.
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
        return None
    if price < lows_seq[-1]:
        return None  # the higher low already broke: the structure is gone
    r1 = resistances[0]
    if (r1 - price) / price > 2 * avg_move:
        return None
    nxt = [r for r in resistances if r > r1 * (1 + avg_move)]
    target = nxt[0] if nxt else max(closes)
    if upper is not None:
        target = min(target, upper)
    stop = lows_seq[-1] * (1 - avg_move / 2)
    entry = r1 * (1 + avg_move / 2)
    rr = (target - entry) / (entry - stop) if target > entry and entry > stop else 0.0
    return {"low_prev": lows_seq[-2], "low_last": lows_seq[-1], "trigger": r1,
            "entry": entry, "stop": stop, "target": target, "rr": rr}


def analyze(closes, price=None, upper=None, lower=None, k=2):
    if len(closes) < 2 * k + 2:
        return {"verdict": "NO DATA", "why": "need at least %d closes" % (2 * k + 2)}
    price = closes[-1] if price is None else price
    moves = [abs(b - a) / a for a, b in zip(closes, closes[1:])]
    avg_move = sum(moves) / len(moves)
    lows = dedupe(swings(closes, k, min))
    highs = dedupe(swings(closes, k, max))
    supports = sorted([x for x in lows if x < price], reverse=True)
    resistances = sorted([x for x in highs if x > price])
    out = {"price": price, "n": len(closes), "lo": min(closes), "hi": max(closes),
           "avg_move": avg_move, "supports": supports[:3], "resistances": resistances[:3]}

    if not supports:
        out.update(verdict="NO SETUP", why="no swing low below price, nothing to place a stop under")
        return out

    s1 = supports[0]
    entry_lo, entry_hi = s1, s1 * (1 + avg_move)
    entry_mid = (entry_lo + entry_hi) / 2
    stop = s1 * (1 - avg_move)
    if resistances:
        target, src = resistances[0], "nearest swing high"
    elif max(closes) > price:
        target, src = max(closes), "window high"
    else:
        target, src = None, None
    if target is not None and upper is not None and target > upper:
        target, src = upper, src + ", capped at today's upper limit"
    if lower is not None and stop < lower:
        stop = lower
    out.update(entry_lo=entry_lo, entry_hi=entry_hi, stop=stop, target=target, target_src=src)

    if target is None:
        out.update(verdict="NO SETUP", why="price at window high, no overhead level to aim at")
        return out

    risk, reward = entry_mid - stop, target - entry_mid
    rr = reward / risk if risk > 0 else 0.0
    extended = price > entry_hi * (1 + avg_move)
    out.update(rr=rr, risk=risk, reward=reward, extended=extended)
    if rr < 2:
        out.update(verdict="SKIP", why="risk/reward under 2",
                   breakout=breakout_watch(closes, k, price, avg_move, resistances, upper))
    elif extended:
        out.update(verdict="WAIT", why="setup valid, buy only inside the entry zone")
    else:
        out.update(verdict="VALID", why="limit buy inside entry zone, stop and target as above")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("history")
    ap.add_argument("--price", type=float, help="current price; default last close")
    ap.add_argument("--upper", type=float, help="today's upper price limit")
    ap.add_argument("--lower", type=float, help="today's lower price limit")
    ap.add_argument("--k", type=int, default=2, help="swing window half-width in days")
    args = ap.parse_args()

    a = analyze(load_closes(args.history), args.price, args.upper, args.lower, args.k)
    if a["verdict"] == "NO DATA":
        sys.exit(a["why"])
    print("price            %.4g" % a["price"])
    print("window           %d closes, low %.4g, high %.4g" % (a["n"], a["lo"], a["hi"]))
    print("avg daily move   %.2f%%" % (a["avg_move"] * 100))
    print("supports         %s" % (", ".join("%.4g" % s for s in a["supports"]) or "none below price"))
    print("resistances      %s" % (", ".join("%.4g" % r for r in a["resistances"]) or "none above price"))
    if "entry_lo" in a:
        print("entry zone       %.4g - %.4g" % (a["entry_lo"], a["entry_hi"]))
        print("stop             %.4g (one avg daily move under support)" % a["stop"])
        if a["target"] is None:
            print("target           none: price at window high, no overhead level to aim at")
        else:
            print("target           %.4g (%s)" % (a["target"], a["target_src"]))
    if "rr" in a:
        print("risk/reward      %.2f (reward %.4g / risk %.4g per share, from entry mid)"
              % (a["rr"], a["reward"], a["risk"]))
        if a["extended"]:
            print("EXTENDED         price is more than one avg move above the entry zone: do not chase")
    print("VERDICT          %s: %s" % (a["verdict"], a["why"]))
    b = a.get("breakout")
    if b:
        print("BREAKOUT WATCH   higher lows %.4g -> %.4g, ceiling %.4g just above" % (b["low_prev"], b["low_last"], b["trigger"]))
        if b["rr"] > 0:
            print("                 trigger: close above %.4g; buy near %.4g, stop %.4g, target %.4g, rr %.2f"
                  % (b["trigger"], b["entry"], b["stop"], b["target"], b["rr"]))
        else:
            print("                 no room above %.4g in this window: fetch longer history" % b["trigger"])


if __name__ == "__main__":
    main()
