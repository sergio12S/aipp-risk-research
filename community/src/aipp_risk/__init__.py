"""Community risk estimates. All values are decimal fractions."""
import math
import struct
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from functools import lru_cache
from importlib.metadata import version
from importlib.resources import files

__version__ = version("aipp-risk")


@dataclass(frozen=True)
class Risk:
    """Upper loss quantile and mean loss across the upper tail."""
    var: float
    es: float


@dataclass(frozen=True)
class Forecast:
    origin: datetime
    samples: int
    confidence: float
    historical: Risk
    filtered: Risk
    memory: Risk


def _number(value):
    if isinstance(value, (str, bytes, bool)):
        raise ValueError("Expected a finite number")
    try:
        number = float(value)
    except (TypeError, OverflowError) as error:
        raise ValueError("Expected a finite number") from error
    if not math.isfinite(number):
        raise ValueError("Expected a finite number")
    return number


def _tail(confidence):
    level = _number(confidence)
    if not 0 < level < 1:
        raise ValueError("Confidence must be between zero and one, exclusive")
    return 1 - Decimal(str(level))


def historical_risk(returns, confidence=0.95):
    """Use equally weighted signed returns. Loss is the negative of return.

    At an exact tail boundary VaR is the smallest loss included in ES.
    """
    tail = _tail(confidence)
    losses = sorted((-_number(r) for r in returns), reverse=True)
    if not losses:
        raise ValueError("Provide at least one observation")
    mass = len(losses) * tail
    whole = int(mass)
    fraction = float(mass - whole)
    if whole == 0:
        return Risk(losses[0], losses[0])
    cutoff = losses[whole if fraction else whole - 1]
    mean = math.fsum(x / float(mass) for x in losses[:whole])
    return Risk(cutoff, mean + cutoff * (fraction / float(mass)))


@lru_cache(maxsize=1)
def _module():
    import wasmtime as wasm
    engine = wasm.Engine()
    binary = files("aipp_risk").joinpath("core.wasm").read_bytes()
    return engine, wasm.Module(engine, binary)


def forecast(candles, confidence=0.99):
    """Forecast next UTC day's long log loss from (hourly open time, close) pairs.

    Include the prior 23:00 UTC candle as the initial price, then 102-10000
    complete UTC days. Each close must be positive and finite.
    """
    import wasmtime as wasm
    tail = _tail(confidence)
    times = []
    log_prices = []
    for timestamp, price in candles:
        if not isinstance(timestamp, datetime) or timestamp.utcoffset() is None:
            raise ValueError("Provide timezone-aware datetime candle open times")
        t = timestamp.astimezone(timezone.utc)
        if not times and (t.hour != 23 or t.minute or t.second or t.microsecond):
            raise ValueError("First candle must open at 23:00 UTC before day one")
        if times and t - times[-1] != timedelta(hours=1):
            raise ValueError("Candles must be consecutive and ordered hourly")
        if len(times) > 240000:
            raise ValueError("Maximum history is 10000 days")
        price = _number(price)
        if price <= 0:
            raise ValueError("Prices must be positive")
        times.append(t)
        log_prices.append(math.log(price))
    n = len(times) - 1
    if n < 102 * 24 or n % 24:
        raise ValueError("Provide an initial candle and at least 102 full UTC days")
    origin = times[-1] + timedelta(hours=1)
    if origin > datetime.now(timezone.utc):
        raise ValueError("Last candle is incomplete")
    changes = [b - a for a, b in zip(log_prices, log_prices[1:])]
    engine, module = _module()
    store = wasm.Store(engine)
    exports = wasm.Instance(store, module, []).exports(store)
    ptr = exports["input"](store)
    memory = exports["memory"]
    memory.write(store, struct.pack(f"<{n}d", *changes), ptr)
    if exports["forecast"](store, n, float(tail)):
        raise ValueError("Invalid state, check for zero-variance windows")
    out = struct.unpack("<6d", memory.read(store, ptr, ptr + 48))
    if not all(map(math.isfinite, out)):
        raise ValueError("Non-finite forecast")
    return Forecast(origin, n // 24 - 22, float(confidence),
                    Risk(*out[:2]), Risk(*out[2:4]), Risk(*out[4:]))
