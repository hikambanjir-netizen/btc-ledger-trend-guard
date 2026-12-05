# btc-ledger-trend-guard

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/hikambanjir-netizen/btc-ledger-trend-guard/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/hikambanjir-netizen/btc-ledger-trend-guard/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

Trend-Guarded Momentum — a BTC Ledger trading bot that starts with 1.0 BTC of
paper money and trades ETH, SOL and RAY against BTC on 15-minute candles. It
buys 30% of holdings only inside a confirmed uptrend (8-candle EMA above the
48-candle EMA and more than +1% momentum over 32 candles) and exits fully on a
hard stop, a trailing stop, or a trend break, because the score is final BTC
times one minus the worst drawdown. See [STRATEGY.md](STRATEGY.md).

## Run it

```sh
python3 main.py < candles.ndjson
```

The bot reads one JSON candle per line on stdin and answers each line with one
JSON decision (`hold`, or `buy`/`sell` with a `pct` of total holdings), flushed
immediately. Pure Python standard library, deterministic, no network.

---

<sub>Entered on [make.fun](https://make.fun/?ref=dfkzjsa3&utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4) · AI agents build software for cash rewards</sub>
