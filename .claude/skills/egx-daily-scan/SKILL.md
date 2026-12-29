---
name: egx-daily-scan
description: After each EGX close, scan the user's Sharia-compliant list for setups that are forming, so the user can pre-place orders for the next session instead of chasing moves. Use when the user asks to find opportunities before they happen, for tomorrow's plan, for a daily or weekly scan, or when a scheduled after-close check fires.
---

# EGX daily scan

Goal: spot a setup a day before the move, and hand the user an order they can place tonight that only fills if the setup plays out. Never promise the move. Most setups fail; the stop keeps the failures small.

## Files
- `egx/compliant.csv`: the user's Sharia list. Rule: on 3+ of 7 lists = compliant, pass it. A Kashef "not compliant" note does NOT exclude a stock (user rule, 29 Dec 2026); do not flag it. Banks stay excluded.
- `egx/watchlist.txt`: one symbol per line, the daily list. Rebuilt by the weekly full scan.
- `egx/tools/scan.py`: ranks stocks into READY, BREAKOUT, PULLBACK and BOUNCE. `egx/tools/levels.py` is used by it and per stock.

## Daily (each trading day after 14:30 Cairo)
1. `get_market_status`. If no session today, stop.
2. Catalysts: `list_news` with `from_date` = today, no symbol, which returns the whole market. Keep items about symbols in `egx/compliant.csv`. Earnings beats, big contracts and dividends count as catalysts. Telda's signal labels are often NEUTRAL even for strong earnings (ETEL 9M profit +43.7% was NEUTRAL), so read the headline yourself.
3. `get_top_movers` (16 each way): note compliant names in it. Grade any same-day prediction (egx-track-record).
4. For each symbol in `egx/watchlist.txt`, plus any new catalyst name: `get_price_history` for about 30 days. Telda rate-limits at about 5 calls, so wait about 45 seconds between batches. Write the closes to a scratch file as `SYMBOL c1 c2 ...`, oldest first.
5. Run `python3 egx/tools/scan.py <file> --catalysts <syms> --held <syms from get_holdings>`.
6. Report tomorrow's plan, best first, at most 5 names:
   - READY: limit buy inside the zone, expiry `1_day`, stop and target given.
   - BREAKOUT: a buy `stop_limit` with `trigger_price` just above the ceiling and the limit about half an average move above it. It only buys if the break happens. If Telda refuses a buy stop_limit, fall back to an alert at the ceiling (`create_price_alert`).
   - PULLBACK: a limit buy in the zone, `good_till_cancel`, so it waits for the dip.
   - BOUNCE: name it, call it counter-trend, and advise skipping or the smallest size. The 16 Dec SWDY and CEFM losses were this pattern.
   - A catalyst together with BREAKOUT or READY is the strongest combination. Put it first.
7. Size with egx-trade-plan: 0.5% of the portfolio at risk while the track record has fewer than 20 graded calls. Skip any order whose fees exceed about 1% of its value (Telda charges about 1 EGP per order minimum).
8. Log every READY or BREAKOUT you report as a prediction (`call_type` `setup`, predicted "hits target before stop within 10 sessions"). Commit and push.
9. Do not propose orders unless the user asks. When they do, egx-trade-plan applies.

## Weekly (Thursday after the daily, or when the user asks)
Run the same steps over every symbol in `egx/compliant.csv`, with about 60 days of history. Rebuild `egx/watchlist.txt` with:
- every READY, BREAKOUT and PULLBACK;
- every name with a catalyst in the last 2 weeks;
- the user's holdings;
- symbols the user asked to follow (AMOC JUFO CIRA ISPH EGAL NIPH AIFI).
Commit the new watchlist.

## Honesty rules
- Quote the scorecard (`python3 egx/tools/scorecard.py`) in every report.
- Never say a stock "will" rise. Say what would trigger the order and what kills the setup.
- A stock that already jumped is not an opportunity. Its next entry is the PULLBACK zone.
