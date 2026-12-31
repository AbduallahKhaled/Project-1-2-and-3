---
name: egx-levels
description: Work out support, resistance, entry zone, stop-loss, target and risk/reward for one EGX stock from Telda price history, and say whether to buy now, wait or skip. Use when the user asks for an entry point, target, stop-loss, sell level or "is this a good price" for an EGX stock.
---

# EGX levels

Compute levels with a script. Do not estimate them by eye.

## Steps

1. Call `get_security` for the symbol. Note `price`, `lower_limit`, `upper_limit` and any `prices_note`.
2. Call `get_price_history` for the last 60 days. Save the raw JSON result to the scratchpad, for example `<scratchpad>/<SYMBOL>.json`.
3. Run:
   ```
   python3 egx/tools/levels.py <scratchpad>/<SYMBOL>.json --price <price> --upper <upper_limit> --lower <lower_limit>
   ```
4. Report the script output: entry zone, stop, target, risk/reward and VERDICT. Round every price to the stock's tick size, because Telda rejects prices that are not on a tick.

## Verdicts

- `VALID`: the price is in or near the entry zone and risk/reward is 2 or more. Hand over to egx-trade-plan.
- `WAIT`: the setup is good, but the price is extended above the entry zone. Do not chase. Propose a limit buy inside the entry zone with a long expiry, or set a price alert.
- `SKIP`: risk/reward is under 2. Do not buy.
- `NO SETUP`: there is no support to put a stop under, or no level to aim at (new high). Do not buy on levels. Say that any target would be a guess.

## Rules

- The stop goes under support, not at a round number.
- The target is the nearest swing high, capped at today's `upper_limit`. Say when the cap applies.
- Levels from 60 days of closes are weak with fewer than 20 closes. Say so if the history is short.
- Daily closes only. The script does not see intraday highs and lows.
