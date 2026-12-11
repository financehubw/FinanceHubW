"""Writes site/ticker.json: last-close prices for the homepage ticker (SENSEX, NIFTY 50, S&P 500, gold, bitcoin, US 10Y).

Runs in GitHub Actions (site-ticker.yml). Free data via yfinance; no key needed. If a symbol fails it is skipped,
and if every symbol fails the old file is left in place so the site never shows made-up numbers.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "site" / "ticker.json"
WANT = [  # symbol, label, value format, change shown as % or basis points
    ("^BSESN", "SENSEX", "{:,.0f}", "pct"),
    ("^NSEI", "NIFTY 50", "{:,.0f}", "pct"),
    ("^GSPC", "S&P 500", "{:,.0f}", "pct"),
    ("GC=F", "GOLD $/oz", "${:,.0f}", "pct"),
    ("BTC-USD", "BTC", "${:,.0f}", "pct"),
    ("^TNX", "US 10Y", "{:.2f}%", "bps"),
]


def main() -> None:
    import yfinance as yf

    items, last = [], None
    for sym, label, fmt, kind in WANT:
        try:
            h = yf.Ticker(sym).history(period="10d", auto_adjust=False)["Close"].dropna()
        except Exception as e:  # network or symbol problem: skip this one
            print(f"{sym}: {e}")
            continue
        if len(h) < 2:
            print(f"{sym}: not enough data")
            continue
        v, p = float(h.iloc[-1]), float(h.iloc[-2])
        if kind == "bps":
            d = round((v - p) * 100)
            change = f"{'+' if d >= 0 else '-'}{abs(d)}bps"
        else:
            c = (v - p) / p * 100
            change = f"{'+' if c >= 0 else '-'}{abs(c):.2f}%"
        items.append({"symbol": sym, "label": label, "value": fmt.format(v), "change": change})
        day = h.index[-1].date()
        last = day if last is None or day > last else last
    if not items:
        print("No prices fetched; keeping the old file.")
        return
    OUT.write_text(json.dumps({"updated": last.strftime("%-d %b %Y") if last else "",
                               "generated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes"),
                               "items": items}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {len(items)} prices to {OUT}")


if __name__ == "__main__":
    main()
