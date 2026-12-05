# Strategy — Trend-Guarded Momentum

The score is `final BTC x (1 - worst drawdown)` over 288 fifteen-minute candles
of ETH, SOL and RAY quoted in BTC, with a 0.3% fee on every fill and a minimum
trade size of 20% of total holdings. That scoring punishes two things above all:
fee churn (each round trip costs 0.6% of the traded slice before any market
move) and sitting in a falling asset (drawdown multiplies the whole result).
So the bot is deliberately selective: it would rather hold BTC than hold a
weak trend.

## Per-asset state

For each asset the bot keeps the close history, a fast EMA (8 candles) and a
slow EMA (48 candles), whether it holds a position, the entry price, the peak
close since entry, the position age, and a cooldown counter. It tracks fills
the way the replay works: an order decided on a line fills at the open of the
asset's next candle, which is exactly the line whose timestamp is 15 minutes
later; if the next line is later than that, the order was rejected and the
state does not change.

## Entry

Buy 30% of total holdings only when both agree:

- the fast EMA is above the slow EMA (an established uptrend, not a bounce), and
- the close has risen more than 1% over the last 32 candles (8 hours of
  sustained momentum, comfortably more than the 0.6% round-trip fee).

After any exit the asset cools down for 4 candles before it can be bought
again, which stops whipsaw re-entries around a flat EMA.

## Exit (sell 100% when any fires)

- price falls 2.5% or more under the entry price (hard stop), or
- price falls 3.75% or more under its peak since entry (trailing stop that
  locks in a run), or
- the fast EMA falls to or below the slow EMA (trend over), or
- 32-candle momentum stops being positive, or
- the position is 96 candles (24 hours) old.

## Why this shape

On the practice window the naive one-candle momentum baseline keeps only
about 0.62 of its BTC after fees and drawdown; this guarded version finishes
above its starting BTC with a worst drawdown of roughly 2%, because most of
the window is spent in BTC and only confirmed multi-hour uptrends are traded,
at a moderate 30% size that caps the equity damage any single asset can do.

The bot is pure Python standard library, uses no randomness and no clock, and
answers every line deterministically, so its two grading runs agree exactly.
