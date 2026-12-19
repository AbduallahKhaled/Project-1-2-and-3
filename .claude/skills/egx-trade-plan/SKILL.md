---
name: egx-trade-plan
description: Turn an EGX setup into Telda order proposals with position sizing, a limit entry, and a stop-loss and take-profit after the fill. Use when the user asks to buy, place orders, invest an amount, set a stop-loss or take-profit, or "make a profit today" on EGX stocks through Telda.
---

# EGX trade plan

Each rule below comes from a real mistake. On 2026-12-16 limit buys were placed at the ask on stocks already up 4-6%. The stop-losses were only discussed, never placed. The buys were also reported as filled before they filled.

## Before any buy

1. Only proceed with a stock that egx-screener found a catalyst for and egx-levels rated `VALID`. For `WAIT`, propose the entry-zone limit only.
2. Call `get_balance`, `get_holdings` and `get_market_status`. Use real `purchase_power`, never an amount the user states. Save the current quantity of the symbol from `get_holdings`. That quantity is the pre-trade baseline.
3. Size the position:
   - Portfolio value = cash + market value of all holdings.
   - Risk budget = 1% of portfolio value. While the egx-track-record gate is failing (fewer than 20 graded calls), use 0.5%.
   - Shares = floor(risk budget / (entry price - stop)).
   - Cap one position at 10% of portfolio value. Also cap it at `purchase_power`.
   - If shares = 0, say that the trade is too small for the stop distance. Do not round up.

## Placing the buy

4. Propose one `limit` buy per stock with `propose_stock_order`. The price must be inside the entry zone, not the ask. Use expiry `good_till_cancel` or `90_days`.
5. If the user sets a same-day deadline ("profit by close"), say that this forces chasing. Offer the entry-zone order instead. Never move the limit to the ask to meet a deadline.
6. Tell the user the order is pending until they approve it in the Telda app. Nothing is placed before that.

## After the buy

7. Use `list_order_proposals` to see the state. `placed` means approved and sent to the exchange. It does not mean filled.
8. Check the fill with `list_orders` (states filled, expired, cancelled, rejected; from_date = order day). Only `state: filled` and `filled_quantity` prove a fill. Do not infer a fill, or the lack of one, from `get_holdings`. Orders can fill seconds after approval, before any "baseline" holdings snapshot. Never say "bought", "filled" or "not filled" before `list_orders` confirms it.
9. Right after the fill, propose sell orders for the filled quantity only. Use the wallet in `available_by_settlement` that holds the new shares (same-day buys often sit in `t0`):
   - Stop-loss: `stop` sell at the egx-levels stop, with the stock's latest close as `--price`.
   - Target: `create_price_alert` at the egx-levels target. Do not also propose a sell order on the same shares. If the user approves a take-profit sell first, the stop can be refused and the shares are left unprotected.
   - `t0` and `t1` sells accept only `1_day` or `immediate` expiry. Tell the user the stop must be proposed again each session until the shares move to `t2`.
   - Shares roll t0 → t1 → t2, one wallet per session. A stop proposed after the close from t0 is refused next day ("insufficient shares"). Propose each day's stop after that session opens, and only after reading the wallet fresh from `get_holdings`. Once the shares are in t2, use `good_till_cancel`.
10. Never touch shares the user held before the trade unless they ask.

## Never

- Never promise a return. Give the profit range only as "if the target is hit", next to the loss "if the stop is hit".
- Never propose an order the user did not ask for.
- Never treat a buy as protected until the stop order shows as placed.
