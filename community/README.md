# AI Price Patterns Risk · Community 0.22.0

Measure historical tail loss and compare three one-day estimates from hourly prices.
Python 3.10+ on platforms supported by Wasmtime. No account, Rust toolchain or market feed required.
The wheel includes a compiled Rust WebAssembly module. It runs locally without network or filesystem imports.
The Rust source and advanced options and portfolio models remain private.

## Install

In a fresh virtual environment, install [aipp-risk from PyPI](https://pypi.org/project/aipp-risk/).

```sh
python -m pip install aipp-risk
aipp-risk --version
```

For this exact release use `python -m pip install aipp-risk==0.22.0`.

## Historical returns

Use signed decimal returns in chronological order. For an exact percentile boundary, VaR is the smallest loss included in the upper tail. ES averages exactly the requested tail mass, including a partial observation if necessary.

```python
from aipp_risk import historical_risk

result = historical_risk([-0.04, -0.02, 0.01, 0.03, 0.00], confidence=0.70)
print(result.var, result.es)  # 0.02, approximately 0.03333
```

The CLI accepts a CSV with a column named `return`. Run `aipp-risk returns.csv --confidence 0.95`.
Loss is minus return. All-positive samples can produce negative loss estimates.

## One-day forecast

```python
from datetime import datetime, timedelta, timezone
from math import exp, sin
from aipp_risk import forecast

# Synthetic prices. The first candle establishes the previous day's close.
start = datetime(2024, 1, 1, 23, tzinfo=timezone.utc)
prices = [(start + timedelta(hours=i), 100 * exp(0.02 * sin(i / 17)))
          for i in range(180 * 24 + 1)]
report = forecast(prices, confidence=0.99)
print(report.origin, report.samples, report.memory, report.filtered, report.historical)
```

Supply consecutive hourly candle open times with positive close prices. Begin at 23:00 UTC before the first day and include 102 to 10,000 complete UTC days. The first 22 days initialize the state. Flat windows can make the state undefined and trigger an error.

Outputs are next-day long log losses, in decimal units. Historical uses completed daily outcomes. Filtered scales them by the ratio of current to prior trailing 24-hour realized volatility. Memory also gives additional weight to 80 similar prior states. At the minimum history all 80 cases are selected. This simplified Community estimator differs from the internal SDK and from the eight-hour variance experiment in the research notebooks.

Research preview only. Small samples can leave less than one effective observation in a tail. These estimates do not model leverage, execution or liquidation. Do not install this distribution alongside the internal SDK of the same name. Use a fresh virtual environment.
