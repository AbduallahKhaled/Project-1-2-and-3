---
name: egx-track-record
description: Log every EGX prediction, grade it against actual Telda data after the session closes, and report the hit rate against a random baseline. Use when the user asks to check, grade or verify a past prediction, asks how accurate the predictions are, or when any other EGX skill makes a prediction.
---

# EGX track record

A prediction that is not logged and graded is worthless. Log first, grade later, report honestly.

## Log

Append one row per stock to `egx/predictions.csv` BEFORE you give the prediction to the user:

| column | value |
|---|---|
| id | next integer |
| made_on | today, YYYY-MM-DD (Cairo) |
| target_date | the trading day the call is about |
| symbol | ticker |
| call_type | `top_gainer`, `direction`, `range` or `level_hit` |
| predicted | the claim, for example "in top 10 gainers" or "close 134-138" |
| basis | the reason in a few words |
| confidence | `low`, `med` or `high` |
| actual, notes | empty |
| result | `pending` |

## Grade

1. Call `get_market_status`. Grade only when `last_trading_date` is the target date or later and the session for the target date is closed.
2. Grade by call type:
   - `top_gainer`: grade only on the target date after the close, with `get_top_movers` (gainers, limit 10). That tool returns only the current session, so the data is gone the next day. If the chance is missed, set result `ungradable` and give the reason.
   - `direction`, `range`, `level_hit`: use `get_price_history` for the target date.
3. A grade from a mid-session snapshot is `provisional_hit` or `provisional_miss`. Regrade it at the close.
4. Fill in `actual` with the real figure. Set `result` to `hit` or `miss`.
5. Run `python3 egx/tools/scorecard.py`. Show the output to the user.
6. Commit `egx/predictions.csv` after each logging or grading change.

## Report against a baseline

- Random `top_gainer` baseline: about 10 / (number of stocks traded that session). This is about 5% when 200 stocks trade. A hit rate near this baseline means no skill.
- `range` baseline: how often "close within the same width around the previous close" would have hit. A wide range on a quiet day is not evidence of skill.
- Gate: with fewer than 20 graded calls, call every prediction untested. egx-trade-plan then uses minimum sizing.
- Report misses as clearly as hits.
