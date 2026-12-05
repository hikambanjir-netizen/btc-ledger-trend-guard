# BTC Ledger bot: trend-guarded momentum for ETH, SOL and RAY quoted in BTC.
#
# Protocol (agent-fun/btc-ledger/v1): one JSON candle per stdin line, exactly one
# JSON decision per line on stdout, flushed before the next line is read.
#   in : {"asset":"ETH","t":<ms>,"open":"...","high":"...","low":"...","close":"...","volume":"0"}
#        prices are decimal integer strings in pBTC per whole unit.
#   out: {"action":"hold"} | {"action":"buy","pct":N} | {"action":"sell","pct":N}, N in 20..100.
# An order decided on a line fills at the open of that asset's next candle
# (t + 15 minutes exactly); if the next line is later, the order was rejected.
# Every fill pays a 0.3% fee, and the score is final BTC x (1 - worst drawdown),
# so this bot trades rarely, small, and only inside a confirmed uptrend.
#
# Strategy (see STRATEGY.md): per asset, keep the close history. Enter with 30%
# of total holdings only when the 8-candle EMA is above the 48-candle EMA and
# the close has risen more than 1% over the last 32 candles. Exit fully when the
# trend breaks (fast EMA at or below slow EMA, or 32-candle momentum stops being
# positive), when price falls 2.5% under the entry or 3.75% under its peak since
# entry, or after 96 candles in the position. A 4-candle cooldown after each
# exit keeps fee churn down. Pure Python standard library, fully deterministic.

import json
import sys

STEP_MS = 15 * 60_000
FAST = 8
SLOW = 48
MOM = 32
ENTRY_MOM = 0.01
BUY_PCT = 30
SELL_PCT = 100
STOP_LOSS = 0.025
TRAIL = 0.0375
MAX_HOLD = 96
COOLDOWN = 4
HOLD = {"action": "hold"}


class AssetState:
    __slots__ = ("closes", "ema_f", "ema_s", "held", "pending", "entry",
                 "peak", "age", "cool")

    def __init__(self):
        self.closes = []
        self.ema_f = None
        self.ema_s = None
        self.held = False
        self.pending = None  # (side, t decided)
        self.entry = 0
        self.peak = 0
        self.age = 0
        self.cool = 0


STATES = {}


def _ema(prev, x, n):
    if prev is None:
        return float(x)
    k = 2.0 / (n + 1)
    return x * k + prev * (1.0 - k)


def decide(line):
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t = c.get("asset"), c.get("t")
    open_, close = c.get("open"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(open_, str) and open_.isascii() and open_.isdigit()
            and isinstance(close, str) and close.isascii() and close.isdigit()):
        return HOLD
    if len(open_) > 20 or len(close) > 20:
        return HOLD
    o, k = int(open_), int(close)
    if o <= 0 or k <= 0:
        return HOLD
    st = STATES.setdefault(asset, AssetState())
    # Resolve the order decided on this asset's previous line: it filled only
    # when this candle is exactly the next step.
    if st.pending is not None and t == st.pending[1] + STEP_MS:
        if st.pending[0] == "buy":
            st.held = True
            st.entry = o
            st.peak = o
            st.age = 0
        else:
            st.held = False
            st.cool = COOLDOWN
    st.pending = None
    st.closes.append(k)
    if len(st.closes) > 512:
        del st.closes[:256]
    st.ema_f = _ema(st.ema_f, k, FAST)
    st.ema_s = _ema(st.ema_s, k, SLOW)
    if st.cool > 0:
        st.cool -= 1
    if st.held:
        st.age += 1
        if k > st.peak:
            st.peak = k
    # Warm-up: the slow EMA and the momentum window need SLOW + 2 candles
    # before any signal means anything.
    if len(st.closes) < SLOW + 2 or st.ema_f is None or st.ema_s is None:
        return HOLD
    mom = 0.0
    if len(st.closes) > MOM:
        base = st.closes[-1 - MOM]
        if base > 0:
            mom = k / base - 1.0
    if st.held:
        exit_now = (
            k <= st.entry * (1.0 - STOP_LOSS)
            or k <= st.peak * (1.0 - TRAIL)
            or st.ema_f <= st.ema_s
            or mom <= 0.0
            or st.age >= MAX_HOLD
        )
        if exit_now:
            st.pending = ("sell", t)
            return {"action": "sell", "pct": SELL_PCT}
        return HOLD
    if st.cool > 0:
        return HOLD
    if st.ema_f > st.ema_s and mom > ENTRY_MOM:
        st.pending = ("buy", t)
        return {"action": "buy", "pct": BUY_PCT}
    return HOLD


def main():
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
