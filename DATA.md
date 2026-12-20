# Snapshot guide

All dates are UTC. Each CSV is a derived research table. SHA256SUMS pins the exact bytes used here. Blank rows preserve missing calendar positions and never count as zero returns.

## Forecast panels

* **volatility.csv** holds daily mean QLIKE from 1 June through 25 November 2026 on Binance USD-M hourly returns. **assets.csv** averages the same panel by symbol. The trailing variance blend has equal weights for recent and historical variance. The EWMA control has hourly decay 0.94.
* **tail.csv** holds daily sums of conditional 90th percentile pinball losses for Q3 2026 on Binance USD-M five-minute returns, initialized with Q2 history. The four forecast columns represent generalized Pareto, empirical nearest rank, equal-mean exponential and constant one. Events count realized surges. Covered counts surges at or below the Pareto quantile.
* **joint.csv**, **ensemble.csv** and **followup.csv** contain Friday, Monday and Thursday observations at 16 UTC from January 2025 to November 2026. Deribit BTC and ETH short European options have 14–90 days remaining, strike divided by index between 0.8 and 1.2 and a valid entry implied volatility. The initial delta hedge remains unchanged for a week. Entry and exit marks attached to trades can be up to 30 minutes old. Only exact instrument matches enter the scores. Missing exits can bias the results.

| Panel | Eligible instrument-weeks | Matched | Weeks with both assets / calendar weeks |
|---|---:|---:|---:|
| Friday | 4,279 | 1,619 | 85 / 97 |
| Monday | 4,325 | 1,433 | 80 / 97 |
| Thursday | 5,396 | 1,943 | 83 / 97 |

CRPS measures distribution error. Pin and pinball measure 95th percentile loss forecast error. Both use loss divided by the initial underlying index. Breach records the fraction above the forecast quantile. Scores average across matched contracts within each asset and then equally across assets. Matched counts include observations outside paired weeks. The Friday hedged experiment followed a failed Tuesday unhedged test of smile adjustments. That earlier panel is outside this snapshot.

## Hedge and portfolio panels

**hedge.csv** spans 98 Fridays with 51 paired BTC and ETH straddle dates. Entry is Friday 10 UTC and expiry the following Friday 08 UTC. Net P&L and execution costs are in basis points of initial spot. Trading uses the next hourly open with 5 bp fees plus 1 bp slippage per side, funding at settlement and flat entry IV per leg. Modeled option fees are capped at 12.5% of premium or intrinsic value with spot-based limits of 3 bp at entry and 1.5 bp at expiry. The model omits margin, liquidation and USD/USDT basis. Fixed means a 0.10 delta band in this panel.

**allocation.csv** contains weekly net portfolio results in basis points after 24 training weeks. Each policy compares equal weights to expanding-window ES95 optimization on previously realized weeks. This table contains active dates only.

## Interpretation

For loss scores, gain equals mean control loss minus mean candidate loss. Relative gain divides by mean control loss. A positive value favors the candidate. Volatility and severity use seven-day blocks. Option and hedge analyses use four-week blocks. Each of 10,000 replicates draws uniform block starts with replacement, wraps at the calendar end and truncates to the original length. The seed is 42. Models share the same sampled rows. Missing dates are omitted after drawing. Event losses divide by the resampled event count.

The lower bound is the empirical quantile at 0.05 divided by the number of contrasts in that family. This one-sided Bonferroni adjustment is local to the specified family. Block bootstrap inference is approximate and depends on temporal stability and block length. It cannot correct for selection across all research iterations. Descriptive comparisons in the explorer may use other controls.
