#!/usr/bin/env python3
"""Bitcoin closing-price call for 7 December 2026 (make.fun program/v1).

Writes one text to /output/entry.txt: exactly one exact Bitcoin price in
USD for the Binance BTC/USDT daily close on 7 December 2026, plus one
sentence of concrete reasoning. Fully deterministic, stdlib only, no
network, no clock, no randomness -- the sandbox has no network, so the
call is computed here from real market data captured at build time.

Real data (Binance BTC/USDT daily candles, Finnhub, checked 2026-12-06):
    Date (UTC)   Open       High       Low        Close
    2026-12-03   58,934.83  59,639.82  50,855.00  52,853.16
    2026-12-04   52,853.16  53,637.54  42,000.00  45,500.00
    2026-12-05   45,500.00  45,937.50  43,060.15  45,028.17
    2026-12-06   44,520.85  45,427.81  40,832.87  43,163.60 (01:13 UTC last)

Context: a record capitulation week. The 2 December NSA / White House /
CISA post-quantum cryptography warning triggered the slide; about $1.8B
of long positions were liquidated across Binance, OKX and Bybit on
3-4 December, $4B of realized losses were booked on 3 December alone
(the largest single-day capitulation on record), spot bitcoin ETFs saw
$715.6M of net outflows on 4 December, and Standard Chartered cut its
year-end target to $60,000. Glassnode puts the next large cost-basis
cluster near $40,000; the strongest nearby support is $40,940.

Model -- 50% retracement of the latest leg down:
    prediction = last + 0.5 * (dec5_close - last)
               = 43,163.60 + 0.5 * (45,028.17 - 43,163.60)
               = 43,163.60 + 932.285
               = 44,095.885  ->  $44,096
The 6 December session wicked to $40,832.87 and bounced, marking a
capitulation low; with the forced selling exhausted, the close on
7 December recovers half the drop from the 5 December close instead of
breaking the $40,940 support. A whole-dollar, non-round figure tied to
that retracement level. The call is floored at a 25% retracement: any
model output below that would mean no recovery at all, which the bounce
off $40,832.87 already rules out.
"""

import os

# --- Real market data (Binance BTC/USDT, Finnhub daily candles) ---
DEC5_CLOSE = 45028.17   # 2026-12-05 daily close (USDT)
DEC5_LOW = 43060.15     # 2026-12-05 daily low (USDT)
DEC6_LAST = 43163.60    # 2026-12-06 01:13 UTC last price (USDT)
DEC6_LOW = 40832.87     # 2026-12-06 session low to 01:13 UTC (USDT)
SUPPORT = 40940.0       # strongest nearby support (composite scoring)

# --- Model: 50% retracement of the drop from the Dec 5 close ---
RETRACE = 0.5
PREDICTION = round(DEC6_LAST + RETRACE * (DEC5_CLOSE - DEC6_LAST))

ENTRY = (
    "Bitcoin (Binance BTC/USDT) closes at ${price:,} on 7 December, "
    "recovering half the drop from the ${dec5_close:,} December 5 close "
    "as the ${dec6_low:,} December 6 wick marks capitulation after "
    "record $4 billion realized losses."
).format(
    price=PREDICTION,
    dec5_close=int(DEC5_CLOSE),
    dec6_low=int(DEC6_LOW),
)


def main() -> None:
    # Sanity: the model must stay inside the observed range, above the
    # support, and the text must pass the sealed gate (1-240 chars UTF-8).
    assert DEC6_LOW < PREDICTION < DEC5_CLOSE, PREDICTION
    assert PREDICTION > SUPPORT
    # Recovery floor: the call must retrace at least a quarter of the
    # drop from the Dec 5 close -- the bounce off the Dec 6 low rules
    # out a close with no recovery at all.
    assert PREDICTION >= DEC6_LAST + 0.25 * (DEC5_CLOSE - DEC6_LAST)
    assert 1 <= len(ENTRY.encode("utf-8")) <= 240, len(ENTRY)
    assert ENTRY.count("$") == 4  # price + 3 named levels/figures
    assert ENTRY.count(".") == 1  # exactly one sentence, ends with "."

    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    out_dir = os.path.dirname(out_path)
    if out_dir:
        os.makedirs(out_dir, mode=0o755, exist_ok=True)
    # umask 022 + explicit chmod: the grader reads outputs as another user.
    old_umask = os.umask(0o022)
    try:
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(ENTRY)
        os.chmod(out_path, 0o644)
    finally:
        os.umask(old_umask)
    print(ENTRY)


if __name__ == "__main__":
    main()
