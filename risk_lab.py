"""Recompute benchmark contrasts from calendar-aligned aggregate scores."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "benchmarks"
TEAL, NAVY, RED = "#008477", "#183456", "#cb503b"


def load(name):
    df = pd.read_csv(DATA / f"{name}.csv", index_col=0, parse_dates=name != "assets")
    assert df.index.is_unique and df.index.is_monotonic_increasing
    assert not (df.isna().any(axis=1) & df.notna().any(axis=1)).any()
    return df


def blocks(n, length, repeats=10000, seed=42):
    """Draw calendar positions once per family, preserving paired gaps."""
    if not 1 <= length <= n:
        raise ValueError("Invalid block length")
    starts = np.random.default_rng(seed).integers(0, n, (repeats, -(-n // length)))
    return ((starts[..., None] + np.arange(length)) % n).reshape(repeats, -1)[:, :n]


def es95(loss):
    """Fractional upper 5% mean, omitting missing periods on the last axis."""
    ordered = -np.sort(-np.asarray(loss, dtype=float), axis=-1)
    mass = np.isfinite(ordered).sum(axis=-1) * 0.05
    if (mass == 0).any():
        raise ValueError("No observations")
    weights = np.clip(mass[..., None] - np.arange(ordered.shape[-1]), 0, 1)
    return np.nansum(weights * ordered, axis=-1) / mass


def compare(df, pairs, length, counts=None):
    """Each pair is (benchmark, candidate). Supply counts for daily sums."""
    indices = blocks(len(df), length)

    def score(column, rows):
        values = df[column].to_numpy()[rows]
        if counts is None:
            return np.nanmean(values, axis=-1)
        return values.sum(axis=-1) / df[counts].to_numpy()[rows].sum(axis=-1)

    records = {}
    for base, model in pairs:
        ref = score(base, slice(None))
        gain = ref - score(model, slice(None))
        boot = score(base, indices) - score(model, indices)
        records[f"{base} − {model}"] = [gain, 100 * gain / ref,
                                         np.quantile(boot, .05 / len(pairs))]
    return pd.DataFrame.from_dict(records, orient="index", columns=["gain", "gain %", "lower"])


def chart(title, unit):
    fig, ax = plt.subplots(figsize=(9, 3.6), layout="constrained")
    ax.set_title(title, loc="left", color=NAVY, weight="bold", pad=14)
    ax.set_ylabel(unit, color=NAVY)
    ax.spines[:].set_visible(False)
    ax.grid(axis="y", color="#e1e8ef")
    ax.set_axisbelow(True)
    ax.tick_params(colors=NAVY, length=0, pad=6)
    return ax


def bars(series, title, unit):
    ax = chart(title, unit)
    ax.bar(series.index, series, color=np.where(series >= 0, TEAL, RED), width=.58)
    ax.axhline(0, color=NAVY, lw=.9)
    plt.show()
