# AIPricePatterns · Risk research

**Research preview 0.22** · Seven executed Jupyter notebooks on crypto variance, option repricing and portfolio risk.

[Read the working paper (PDF)](crypto-risk-0.22.pdf) · [Inspect the data guide](DATA.md)

The strongest result here comes from modeling spot and implied volatility together. On 85 paired Fridays this reduced mean continuous ranked probability score (CRPS) by **5.68%** versus frozen implied volatility. It is a separate experiment from neighbor search. Selecting similar patterns still trails pooling all eligible episodes by **0.71%** on mean QLIKE.

Open [the score explorer](index.html) locally in a browser to switch controls and inspect individual dates. The page works offline. GitHub displays its source, so download the repository to use the controls.

## Community SDK

Install the compiled research preview in a fresh Python 3.10+ environment.

```sh
python -m pip install https://github.com/sergio12S/aipp-risk-research/releases/download/community-v0.22.0/aipp_risk-0.22.0-py3-none-any.whl
```

[Examples and input conventions](community/README.md) · [Release files and checksums](https://github.com/sergio12S/aipp-risk-research/releases/tag/community-v0.22.0)

The SDK computes historical VaR and expected shortfall and compares daily risk forecasts. The notebooks run independently of this package.

## Read the experiments

| Notebook | Main observation |
|---|---|
| [01 · Volatility](notebooks/01_volatility_forecasting.ipynb) | Pattern reduces QLIKE by 18.10% vs EWMA and 29.94% vs trailing variance. The pooled control wins overall. |
| [02 · Neighbor selection](notebooks/02_pattern_recognition.ipynb) | Selection helps BTC and ZEC but loses on ETH and SOL. |
| [03 · Tail severity](notebooks/03_tail_risk_evt.ipynb) | Conditional Q90 improves on the empirical quantile. The exponential control remains competitive. |
| [04 · Option repricing](notebooks/04_options_repricing.ipynb) | Joint improves on fixed IV. Conditional and smile adjustments increase loss. |
| [05 · Dynamic hedging](notebooks/05_dynamic_hedging.ipynb) | Adaptive saves 25.33 bp vs hourly execution but loses 43.61 bp of ES95 vs a fixed band. |
| [06 · Allocation](notebooks/06_portfolio_optimization.ipynb) | Three of five policies improve on tail loss over only 27 evaluation weeks. |
| [07 · Benchmark comparison](notebooks/07_benchmark_comparison.ipynb) | Monday adaptive mixing fails. Thursday tail fitting improves two scores vs Joint on overlapping history. |

## Recompute locally

Use Python 3.11. From the repository root on macOS or Linux run

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python run.py
python explore.py
```

The runner checks the eight CSV digests and executes each notebook in a fresh kernel. Add `--write` to refresh saved outputs. For interactive editing install `jupyterlab` in the same environment and run `jupyter lab`.

## Evidence boundary

The [snapshot guide](DATA.md) explains the inputs, exclusions and uncertainty calculations. You can reproduce reported aggregate comparisons and inspect the math. Rebuilding the original forecasts, checking raw tape quality and independently auditing historical feature timing require data and software outside this release. The small synthetic examples are labeled in the notebooks.

Lower forecast loss does not guarantee lower trading losses. These historical panels share market periods and include experiments motivated by earlier findings. No global superiority claim, investment recommendation or license to redistribute underlying market data is implied.
