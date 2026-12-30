# Notebook structure and conventions

Use this as the default skeleton for a signal research notebook. Adapt section details to the signal and data, but keep the order, reproducibility and honesty requirements. The canonical implemented example is `notebooks/01_momentum_research.ipynb`.

## Cell 0 — title and question (Markdown)

- Title: signal family, universe and sample period.
- Research question in one or two sentences.
- State the hypothesis/direction and why it might earn a premium or be useful.
- Note that results will be added from actual execution (do not pre-fill results).

## Cell 1 — overview (Markdown)

Brief study protocol: data sources, point-in-time handling, design and holdout periods, baseline costs, benchmarks and robustness plan. Differences from a standard convention should be explicit.

## Setup (code)

- `%matplotlib inline`
- Standard imports: `numpy`, `pandas`, `matplotlib.pyplot`, `scipy.stats`, `IPython.display` where needed.
- Resolve `NB_DIR` from `Path.cwd()` whether the kernel starts in the repo root or `notebooks/`.
- Import shared functions from `quant_core` and study data helpers.
- Configure constants: sample dates, design/holdout boundaries, costs, universe, random seed if needed, output directories.
- Configure plotting style consistently with the existing notebook.
- Print library versions (`quant_core`, pandas, NumPy).
- Create output directories if missing.

## 1. Data and coverage

- Load point-in-time membership and the signal's required data (prices, fundamentals, estimates, alternative data, etc.).
- Document source, timestamp semantics, adjustments and caching. Cache raw downloads under `notebooks/data/`.
- If using point-in-time S&P 500 membership, apply the membership rule (a name is a member on date `D` if it is in the last historical row with effective date `<= D`) and map tickers to the data source's ticker format.
- Align all inputs to a common panel. Signal values at decision date `t` must use data available at or before `t`; never use the return being predicted.
- Produce diagnostics:
  - number of members per period,
  - number of members with usable signal/data,
  - coverage by year (actual numbers),
  - missing/delisted/renamed tickers and the resulting bias risk.
- State clearly whether the study is survivorship-free; if not, quantify the gap.

## 2. Signal construction and evaluation

- Construct the `date × ticker` signal matrix, masked to the investable universe.
- Verify lag/warm-up periods: skip lookback windows so no same-period future data leaks in; print the first valid signal date.
- Compute forward returns with the shared `forward_returns` helper.
- Evaluate:
  - Spearman information coefficient per date and summary statistics (observations, mean, std, t-stat, positive share),
  - quintile mean returns, Q5−Q1 spread and t-statistic.
- Save a signal evaluation table/figure if useful.

## 3. Portfolio backtests

- Build weights from the signal using `quant_core.portfolio` helpers (equal weight, rank or quantile weights); state gross leverage, long/short legs and any constraints.
- Pass prices and target weights to `run_backtest` with the baseline one-way cost. Do not reimplement timing, leverage normalisation or cost deduction.
- Include meaningful comparisons, typically:
  - long-only top quantile,
  - long-short extreme quantiles where appropriate,
  - equal-weight universe,
  - market benchmark (e.g. SPY or the relevant index/ETF).
- Report metrics with `quant_core.risk`: months, CAGR, volatility, Sharpe, Sortino, max drawdown, t-stat, CAPM alpha/beta (and alpha t-stat), turnover.
- Plot cumulative growth and drawdown for the design sample.
- Document risk-free-rate assumption (currently 0%) and omitted frictions (borrow, financing, taxes, impact).

## 4. Transaction-cost sensitivity

- Re-run key strategies at 0, 5, 10 and 20 bps one-way (or justify another grid) and tabulate CAGR/Sharpe by strategy and cost level.
- Explain the turnover measure and whether drift or borrow costs are excluded.

## 5. Robustness

- **Sub-periods:** split the design sample into sensible non-overlapping blocks and compare strategy vs benchmarks.
- **Signal variants:** e.g. alternative lookbacks/parameters, volatility scaling, residualisation against a benchmark, or other economically motivated variants. Only add variants justified by the study.
- **Parameter grid:** define lookbacks/holding periods/etc. before running; compute every cell; do not cherry-pick after seeing results.
- **Trial log:** append every tried strategy/configuration (including variants and grid cells) with parameters and key design/holdout metrics. Save it to `notebooks/results/`.

## 6. Out-of-sample holdout

- Keep the holdout untouched during design, variant selection and grid selection.
- Evaluate the pre-selected baseline(s) and grid winner on the holdout exactly as specified.
- Report holdout metrics, IC and quintiles with sample size; note when the holdout is short and statistical power is low.

## 7. Multiple testing and deflated Sharpe

- If a grid or multiple variants were tried, apply a multiple-testing adjustment (e.g. deflated Sharpe ratio using the Bailey/López de Prado formula as in the existing notebook).
- Charge the adjustment with the actual number of trials.
- Explain what the adjustment does and does not fix.

## 8. Stress / crash diagnostics

- Examine at least one relevant crisis period (for equities, typically 2020; choose a period relevant to the signal/universe otherwise).
- Show monthly strategy returns, worst months and intra-year drawdown behaviour; compare with the benchmark.

## 9. Limitations and interpretation

- Summarise the answer to the research question honestly, tied to actual numbers.
- Data limitations: coverage, missing/delisted names, source biases, timestamps.
- Method limitations: sample length, portfolio construction, costs excluded, risk-free assumption, multiple testing.
- Regime dependence and what would be needed to make the result more credible.

## 10. Reproducibility and references

- Library versions, data sources/URLs, commands to re-run, list of generated files.
- State whether data downloads require network access and where caches live.

## Output naming

Use a short study slug (e.g. `momentum_sp500`, `value_sp500`):

- Tables: `notebooks/results/<slug>_<table>.csv`
- Figures: `notebooks/figures/<slug>_fig<N>_<description>.png`

For the existing momentum study, keep existing filenames unchanged. New studies should use prefixed names so they do not overwrite prior outputs.
