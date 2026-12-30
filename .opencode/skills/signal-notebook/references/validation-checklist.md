# Signal notebook validation checklist

Work through this before reporting a notebook complete.

## Research design

- [ ] Research question, hypothesis and signal direction are explicit.
- [ ] Universe and point-in-time membership rule are documented.
- [ ] Signal at decision date `t` uses only information available by `t`; warm-up/lag is checked.
- [ ] Decision/return timing is explicit (`run_backtest` convention: weights at `t` earn the next period return).
- [ ] Design and holdout periods are separated; the holdout was not used for signal/variant/grid selection.
- [ ] Every tested configuration is in the trial log; trial count is used for multiple-testing adjustment where applicable.
- [ ] Portfolio rules (quantiles, long/short, gross leverage, weighting) are stated.

## Data

- [ ] Data sources, adjustments and cache locations are documented.
- [ ] Coverage is measured on the actual panel: overall mean/minimum and by period/year.
- [ ] Missing/delisted tickers and resulting survivorship or selection bias are described.
- [ ] No fabricated values, no silent forward-fill across unavailable history, no unacknowledged missing data.
- [ ] Universe/benchmark alignment is checked; no stale constituents or lookahead mask.

## Signal evaluation

- [ ] Signal is a `date × ticker` matrix aligned to the universe.
- [ ] IC uses next-period forward returns and reports n, mean, std, t-stat and positive share for design and holdout.
- [ ] Quintile returns and Q5−Q1 spread/t-stat are reported.
- [ ] Evaluation uses `quant-core` helpers rather than duplicated formulas.

## Backtests and costs

- [ ] `run_backtest` handles timing, gross-leverage normalisation and cost deduction.
- [ ] Baseline cost is stated; sensitivity covers 0/5/10/20 bps or a justified alternative.
- [ ] Benchmarks include equal-weight universe and a market benchmark where meaningful.
- [ ] Metrics include months, CAGR, volatility, Sharpe, Sortino, max drawdown, t-stat, alpha/beta and alpha t-stat as appropriate.
- [ ] Turnover is reported; excluded costs (borrow, financing, taxes, impact) are listed.
- [ ] Risk-free-rate assumption is explicit.

## Robustness and honesty

- [ ] Sub-period results are reported.
- [ ] Signal variants and parameter grid are complete and all cells are logged.
- [ ] Grid/variant conclusions distinguish design from holdout.
- [ ] Stress-period diagnostics are included and discussed.
- [ ] Deflated Sharpe (or equivalent) is calculated with the actual number of trials and explained.
- [ ] Negative/weak results are reported plainly; no cherry-picking or overstated claims.
- [ ] Limitations section covers data, sample, costs, construction and multiple testing.

## Execution and artifacts

- [ ] Notebook runs cleanly from a fresh kernel with `ipynb_run` (`mode="all"`).
- [ ] `ipynb_inspect` shows zero errors, clean execution order and no missing execution counts.
- [ ] `ipynb_state` shows no stale cells; if edits occurred after execution, rerun.
- [ ] `ipynb_repro` findings are reviewed and any material reproducibility warnings addressed or documented.
- [ ] Outputs are saved in the notebook.
- [ ] Result CSVs exist under `notebooks/results/`; figures exist under `notebooks/figures/`; filenames are prefixed for new studies.
- [ ] Final summary cites real executed numbers and lists created/updated files.
