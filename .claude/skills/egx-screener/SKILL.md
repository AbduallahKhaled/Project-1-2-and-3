---
name: egx-screener
description: Find EGX (Egyptian Exchange) stock candidates through Telda, and check why each one moved before calling it a buy. Use when the user asks what to buy, which EGX stocks look good, what tomorrow's top gainers will be, or for a screen of top movers or a watchlist.
---

# EGX screener

Find candidates. Check the catalyst for each one. Hand valid setups to egx-levels. Never pick a stock from a %-move list alone.

## Steps

1. Call `get_market_status`. Note `state`, `last_trading_date` and `next_open_at`. Say whether the data is from a live session or the last close.
2. Build the candidate list: `get_top_movers` (direction both, limit 16), the user's watchlist (`get_watchlists`), or symbols the user names.
3. For each candidate, check the catalyst with `list_news` and `list_events` for that symbol. Load their schemas with ToolSearch first if needed. Put each stock in one class:
   - `earnings`: results or guidance released.
   - `corporate_action`: dividend, stock split, rights issue, buyback, tender offer.
   - `disclosure`: contract, acquisition, board decision, other material news.
   - `none`: nothing found. Label it **noise mover**.
4. Remove from the buy list:
   - noise movers. Keep them only as "watch".
   - stocks within 2% of today's `upper_limit` (from `get_security`). No room is left today, and the risk of a reversal is high.
   - stocks that already moved more than 3 average daily moves today. They are extended.
5. Run egx-levels on each stock that is left.
6. Output one ranked list: symbol, catalyst class with a one-line reason, egx-levels verdict, risk/reward. Rank VALID before WAIT. Inside each group, rank by risk/reward.
7. If you name any stock as a prediction (for example "tomorrow's top gainer"), log it with egx-track-record before you answer.

## Rules

- A catalyst is a reason. It is not a forecast. Say so.
- Do not call a stock a buy if egx-levels returns SKIP or NO SETUP.
- When `prices_note` is present, tell the user that prices are delayed.
- Telda data is facts. Your ranking is your view, not Telda's. Label it as your view.
- Before stating any confidence, quote the current scorecard from egx-track-record. While it reports fewer than 20 graded calls, call every pick "untested".
