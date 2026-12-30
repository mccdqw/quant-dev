# Cross-Sectional Momentum in the S&P 500, 2010–2024

**Research note — Phase 1.** Executed notebook: [`notebooks/01_momentum_research.ipynb`](../../notebooks/01_momentum_research.ipynb). Figures and CSV outputs are under [`notebooks/figures/`](../../notebooks/figures/) and [`notebooks/results/`](../../notebooks/results/).

## Question

Does classic 12-1 cross-sectional momentum — buy last year's winners, short last year's losers, skipping the most recent month — still earn a reliable premium among S&P 500 stocks once we use point-in-time index membership, realistic trading costs, and a strict out-of-sample holdout?

**Short answer: no, not as a standalone strategy in this sample.** The signal is weak and regime-dependent, long-only momentum trailed both SPY and an equal-weight S&P 500 basket over the 2010–2021 design sample, and the long-short factor lost money. The 2022–2024 holdout was mildly more favourable but statistically indistinguishable from zero. A large, quantified data-coverage caveat applies (below).

## Data and protocol

| Item | Choice |
|---|---|
| Membership | Point-in-time S&P 500 constituents from [fja05680/sp500](https://github.com/fja05680/sp500) (`S&P 500 Historical Components.csv`, 765 change dates 1996–2026). A stock is a member on date $D$ if it appears in the last row with effective date $\le D$. |
| Prices | Yahoo Finance adjusted closes via `yfinance` (`auto_adjust=True`), downloaded daily 2009–2024 and sampled at month-end. Cached locally under `notebooks/data/` (gitignored). |
| Universe | The subset of point-in-time members with usable Yahoo price history (596 of 872 tickers; see coverage below). |
| Benchmark | SPY adjusted close (total-return proxy), aligned to each strategy's return months. |
| Signal | 12-1 momentum: $s_{i,t} = P_{i,t-1}/P_{i,t-12} - 1$, cross-sectional rank at each month-end. |
| Portfolios | Long-only top quintile (equal-weight) and long-short top/bottom quintile (50/50 legs, gross exposure 1.0). Equal-weight all valid members is a passive alternative. |
| Timing | Weights formed at month-end $t$ earn the return from $t$ to $t+1$ (`run_backtest` shifts weights one month internally). |
| Costs | 10 bps one-way on $\sum_i |w_{i,t}-w_{i,t-1}|$; sensitivity at 0, 5, 10 and 20 bps. No drift adjustment, no short borrow/financing cost. |
| Risk-free rate | 0%. Sharpe and Sortino are therefore excess-of-zero, not excess-of-cash. |
| Design sample | Decisions Jan 2010 – Nov 2021 (143); return months Feb 2010 – Dec 2021 (143). |
| Holdout | Return months Jan 2022 – Dec 2024 (36), from the 2021-12-31 decision onward. Not used for signal or portfolio choices. |
| Robustness | Sub-periods 2010–2015 and 2016–2021; 6-1, 9-1, risk-adjusted and residual momentum; 4 × 3 grid of lookbacks (3/6/9/12, skip 1) and holding periods (1/3/6 months) = 12 trials. All 15 strategy configurations are logged. |

### Data coverage — the main caveat

The membership file is point-in-time and includes delisted, acquired and renamed companies as traded at the time. Yahoo does not have usable price history for **276 of the 872** tickers that were members at some point in 2009–2024. The consequence is material:

| Year | Avg. index members | Avg. members with prices | Coverage |
|---:|---:|---:|---:|
| 2010 | 500.0 | 310.2 | 62.0% |
| 2012 | 500.0 | 326.0 | 65.2% |
| 2015 | 503.0 | 357.9 | 71.2% |
| 2017 | 505.0 | 393.7 | 78.0% |
| 2020 | 505.0 | 438.6 | 86.8% |
| 2022 | 503.7 | 458.4 | 91.0% |
| 2024 | 503.1 | 477.8 | 95.0% |

Over 2010–2024, **78.0% of S&P 500 member-months have usable prices** (minimum 61.0%). In 2010 the tradable universe averages roughly 310 names, not 500. Missing firms are systematically those that were acquired, delisted, went bankrupt or were renamed — events correlated with returns. Cross-sectional ranks, especially the loser tail and momentum-crash exposures, are therefore biased in ways whose sign is unknown. This is **not** a survivorship-free backtest. The holdout (91–95% coverage) is much less affected than the design sample; the 2010s results should be read as applying to the available large-cap subset, not the full index. Obtaining delisting-complete data (e.g. CRSP) is the single highest-value improvement.

## 1. Signal strength: IC and quintile sorts

Rank IC is the monthly cross-sectional Spearman correlation between the 12-1 signal and next-month return. Design sample, 143 months:

| Metric | Design (Jan 2010 – Nov 2021) | Holdout (Dec 2021 – Nov 2024) |
|---|---:|---:|
| Months | 143 | 36 |
| Mean IC | −0.001 | +0.024 |
| IC std | 0.208 | 0.204 |
| IC t-stat | −0.08 | 0.69 |
| Positive months | 50.3% | 58.3% |

| Quintile (Q1 = lowest momentum) | Design mean monthly return | Holdout mean monthly return |
|---|---:|---:|
| Q1 | 1.43% | 0.26% |
| Q2 | 1.39% | 0.51% |
| Q3 | 1.38% | 0.64% |
| Q4 | 1.27% | 0.47% |
| Q5 | 1.30% | 0.81% |
| **Q5 − Q1 spread** | **−0.13%/mo** (t = −0.34) | **+0.56%/mo** (t = 0.80) |

There is no monotonic momentum premium in the design sample: Q1 actually edged out Q5. The holdout spread is positive but insignificant with only 36 observations.

![Design quintile returns](../../notebooks/figures/fig2_design_quintiles.png)

![Design IC series](../../notebooks/figures/fig3_design_ic.png)

## 2. Portfolio backtests

Net of 10 bps one-way costs. Alpha and beta are from a monthly CAPM regression against SPY (alpha annualized; t-statistic uses the intercept standard error). Max drawdown is on the month-end equity curve. Turnover is average monthly one-way turnover (sum of absolute weight changes; 0.51 means roughly 51% of the portfolio is traded per month).

### Design sample, Feb 2010 – Dec 2021

| Strategy | Months | CAGR | Vol | Sharpe | Sortino | Max DD | t-stat | Alpha | Alpha t | Beta | Turnover/mo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 12-1 long-only (top quintile) | 143 | 14.39% | 14.86% | 1.01 | 1.67 | −22.50% | 3.48 | −0.28% | −0.15 | 0.99 | 0.51 |
| 12-1 long-short (20/20) | 143 | −1.89% | 7.91% | −0.17 | −0.24 | −24.99% | −0.60 | 1.78% | 0.78 | −0.20 | 0.48 |
| Equal-weight universe | 143 | 15.93% | 15.44% | 1.05 | 1.73 | −26.96% | 3.63 | −0.57% | −0.51 | 1.09 | 0.01 |
| 12-1 risk-adjusted long-only | 142 | 13.70% | 13.22% | 1.08 | 1.81 | −19.61% | 3.73 | 1.18% | 0.66 | 0.86 | 0.48 |
| Residual momentum long-only | 107 | 12.13% | 14.18% | 0.88 | 1.40 | −23.94% | 2.63 | −2.52% | −1.13 | 0.95 | 0.49 |
| SPY (buy & hold) | 143 | 15.33% | 13.78% | 1.12 | 1.88 | −19.45% | 3.87 | — | — | — | 0.00 |

- Long-only 12-1 momentum **underperformed both SPY and the equal-weight universe** on CAGR and Sharpe, with higher volatility than SPY and a larger drawdown. Its alpha is economically and statistically indistinguishable from zero (−0.28%/yr, t = −0.15).
- The long-short factor **lost money** (−1.89% CAGR, Sharpe −0.17) before any borrow costs. Its CAPM alpha is positive (1.78%/yr) because it had a negative beta (−0.20) in a rising market, but t = 0.78.
- Risk-adjusted momentum (12-1 return divided by trailing 12-month volatility) improves Sharpe to 1.08 and drawdown to −19.61%, but still trails SPY's 1.12 and has an insignificant alpha (t = 0.66).
- Residual momentum (rolling 36-month market-model residuals, active from Feb 2013) has the weakest result: 12.13% CAGR and Sharpe 0.88 over its 107 months, versus 15.49% CAGR / Sharpe 1.04 for the equal-weight universe over the same window.

![Design cumulative returns and drawdown](../../notebooks/figures/fig1_design_cumulative.png)

### Holdout, Jan 2022 – Dec 2024 (36 months)

| Strategy | Months | CAGR | Vol | Sharpe | Sortino | Max DD | t-stat | Alpha | Alpha t | Beta | Turnover/mo |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 12-1 long-only (top quintile) | 36 | 10.46% | 19.01% | 0.48 | 0.80 | −15.79% | 0.84 | −0.86% | −0.18 | 0.99 | 0.50 |
| 12-1 long-short (20/20) | 36 | 3.64% | 7.24% | 0.38 | 0.52 | −8.39% | 0.65 | 3.70% | 0.87 | −0.09 | 0.49 |
| Equal-weight universe | 36 | 6.75% | 18.56% | 0.35 | 0.56 | −18.00% | 0.61 | −3.57% | −0.96 | 1.00 | 0.01 |
| 12-1 risk-adjusted long-only | 36 | 9.77% | 17.65% | 0.47 | 0.76 | −14.84% | 0.81 | −1.03% | −0.24 | 0.92 | 0.48 |
| Residual momentum long-only | 36 | 10.92% | 19.44% | 0.58 | 0.97 | −16.96% | 1.00 | 1.26% | 0.23 | 0.99 | 0.50 |
| SPY (buy & hold) | 36 | 11.29% | 17.40% | 0.58 | 0.90 | −20.25% | 1.01 | — | — | — | 0.00 |

The holdout is kinder to momentum than the design sample: the signal IC is positive (+0.024), the long-short factor earns +3.64% CAGR, and long-only momentum beats the equal-weight universe (10.46% vs 6.75%) with a smaller drawdown than SPY. But with 36 months, **nothing is statistically significant** (all return t-stats and alpha t-stats are ≤ 1.01). Long-only momentum still trails SPY on CAGR and Sharpe, and the residual variant's 0.58 Sharpe merely matches SPY. A three-year window spanning the 2022 value/energy rotation and the 2023–2024 mega-cap rally is far too short to declare momentum "back"; it is also too short to overturn the 143-month design result.

![Holdout cumulative returns and quintiles](../../notebooks/figures/fig5_holdout.png)

For context, the continuous full sample (Feb 2010 – Dec 2024, 179 months) gives long-only 12-1 CAGR 13.01%, Sharpe 0.88, MDD −22.50%, alpha −0.41% (t = −0.24), versus SPY 14.02% / 0.99 / −23.93% and equal-weight 13.61% / 0.89 / −26.96%. The long-short factor's full-sample CAGR is −1.02% (Sharpe −0.07). Full numbers are in `notebooks/results/full_metrics.csv`.

## 3. Costs

Average monthly turnover is about 0.5 for 12-1 long-only and long-short. Re-running the design sample at different one-way cost assumptions:

| Cost (bps) | Long-only CAGR | Long-only Sharpe | Long-short CAGR | Long-short Sharpe | Risk-adj. CAGR | Risk-adj. Sharpe |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 15.08% | 1.05 | −1.33% | −0.10 | 14.35% | 1.13 |
| 5 | 14.73% | 1.03 | −1.61% | −0.14 | 14.03% | 1.11 |
| 10 | 14.39% | 1.01 | −1.89% | −0.17 | 13.70% | 1.08 |
| 20 | 13.71% | 0.97 | −2.45% | −0.25 | 13.05% | 1.04 |

At 20 bps, the long-only cost drag is about 1.37% per year of CAGR. The long-short strategy loses money even at **zero** cost, so costs are not what kills it. The cost model is simple — no bid–ask spread, market impact, short borrow or financing, taxes or drift between rebalances. Realistic shorting costs would make the long-short result worse, and the 10–20 bps range is optimistic for the short book.

## 4. Robustness (design sample only)

### Sub-periods

| Period | Months | Mean IC | IC t-stat | Long-only CAGR | Long-only Sharpe | EW Sharpe | SPY Sharpe |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2010–2015 | 71 | +0.026 | 1.20 | 14.97% | 1.04 | 1.12 | 1.06 |
| 2016–2021 | 72 | −0.029 | −1.06 | 14.89% | 0.97 | 0.99 | 1.17 |

IC is weakly positive in the first half and flips negative in the second. Momentum's Sharpe is roughly in line with the equal-weight universe and below SPY in 2016–2021. There is no sub-period with a clear, statistically meaningful edge.

### Signal variants (long-only top quintile, 10 bps)

| Variant | Months | CAGR | Vol | Sharpe | Max DD | Turnover/mo | Mean IC | IC t-stat |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 12-1 baseline | 143 | 14.39% | 14.86% | 1.01 | −22.50% | 0.51 | −0.001 | −0.08 |
| 6-1 | 143 | 14.14% | 15.50% | 0.95 | −25.28% | 0.72 | −0.005 | −0.28 |
| 9-1 | 143 | 15.17% | 14.74% | 1.06 | −21.03% | 0.58 | +0.002 | 0.15 |
| 12-1 risk-adjusted | 142 | 13.70% | 13.22% | 1.08 | −19.61% | 0.48 | 0.000 | 0.02 |
| 12-1 residual (from 2013) | 107 | 12.13% | 14.18% | 0.88 | −23.94% | 0.49 | −0.015 | −0.86 |

None beats SPY's design Sharpe of 1.12. Shorter and longer lookbacks produce near-zero ICs; risk-adjustment cuts volatility but not enough to matter.

### Parameter grid: lookback × holding period

Twelve long-only top-quintile configurations, 10 bps, same design window. Holding period $h$ means rebalancing every $h$ months.

| Lookback (skip 1) | Sharpe (1m / 3m / 6m hold) | CAGR (1m / 3m / 6m) | Turnover/mo (1m / 3m / 6m) |
|---:|---|---|---|
| 3 | 1.02 / 0.99 / 0.93 | 15.64% / 16.25% / 14.59% | 1.14 / 0.51 / 0.26 |
| 6 | 0.95 / 1.10 / 1.12 | 14.14% / 16.60% / 16.64% | 0.72 / 0.42 / 0.26 |
| 9 | 1.06 / **1.15** / 1.12 | 15.17% / **17.51%** / 16.63% | 0.58 / 0.32 / 0.23 |
| 12 | 1.01 / 1.01 / 0.98 | 14.39% / 14.63% / 14.50% | 0.51 / 0.29 / 0.21 |

The best cell is 9-1 lookback, 3-month hold: design CAGR 17.51%, volatility 15.33%, Sharpe 1.15, max drawdown −20.98%, turnover 0.32/month. Longer holds mechanically cut turnover (for 12-1, 0.51 → 0.21/month) but barely move Sharpe. The best cell is a **post-hoc selection from 12 trials**: on the holdout it earned 9.49% CAGR, Sharpe 0.49 and −16.62% max drawdown — essentially the same as plain 12-1 (10.46%, 0.48, −15.79%), with no out-of-sample improvement.

![Parameter grid Sharpe heatmap](../../notebooks/figures/fig4_grid_sharpe.png)

## 5. The 2020 momentum crash

In 2020 the long-short portfolio returned **−3.13%** with an intra-year month-end drawdown of −13.78%. Its three worst months were November 2020 (−9.8%), April 2020 (−5.5%) and December 2020 (−1.9%). Positive vaccine efficacy news in November 2020 triggered a violent rotation out of 2020's winners (mega-cap technology, stay-at-home names) into beaten-down cyclicals and value — the classic short-leg squeeze of a momentum portfolio. Long-only momentum was far less exposed (+15.34% in 2020 vs SPY +18.33%), because its long book still participated in the rally, but the episode shows why long-short momentum needs crash-risk controls (volatility scaling, beta neutrality, risk models) before being investable.

![2020 momentum crash](../../notebooks/figures/fig6_2020_crash.png)

## 6. Multiple testing and trial accounting

Every configuration evaluated on the design sample is in `notebooks/results/trials.csv`: 12 grid cells plus long-short, risk-adjusted and residual variants = **15 distinct strategy configurations** (cost-sensitivity runs are additional cost assumptions of the same strategies, not new signals). Benchmarks are not trials. The holdout was not used to choose any configuration; the grid winner's holdout is reported only as a post-hoc diagnostic.

A maximum-of-many-trials Sharpe is upward biased. Using the deflated Sharpe ratio (Bailey & López de Prado, 2014), which adjusts for the number of trials, skewness and kurtosis:

| Strategy | Months | Trials $N$ | Sharpe (ann.) | $E[\max SR]$ under null | Deflated Sharpe |
|---|---:|---:|---:|---:|---:|
| Grid winner (best of 12) | 143 | 12 | 1.15 | 0.48 | 0.983 |
| 12-1 baseline long-only | 143 | 15 | 1.01 | 0.51 | 0.941 |

The grid winner's in-sample Sharpe of 1.15 looks high relative to the 0.48 expected maximum under the null with 12 trials (DSR 0.983) — which is exactly why the holdout matters: it delivered only 0.49 out of sample. The pre-specified 12-1 baseline, charged for all 15 trials, has DSR 0.94. The DSR is itself a heuristic (i.i.d. returns, single selection stage); the robust conclusion is simply that 15 tested configurations produced no convincing out-of-sample edge.

## 7. Limitations

1. **Survivorship / coverage bias (largest).** Only 78.0% of 2010–2024 index member-months have usable Yahoo prices (61% minimum in 2010; ~95% in 2024). 276 of 872 point-in-time tickers are missing, mostly due to delisting, acquisition or renaming. Results are conditional on Yahoo availability and not representative of the full S&P 500.
2. **Execution.** Signals use month-end closes and assume execution at the same close; no next-open/VWAP slippage. Costs omit bid–ask spread, market impact, commissions, taxes, management fees, short borrow and financing, and drift between rebalances. The sentinel risk-free rate is 0%, which flatters absolute Sharpe/Sortino in the 2022–2024 holdout (T-bills yielded ~4–5%) for both strategies and benchmarks.
3. **Construction.** Equal-weighted quintiles ignore sector, beta and factor exposures, liquidity and capacity; there are no short-sale constraints or crash-risk overlays. Each leg holds roughly 95–100 names. Residual momentum uses a single-factor market model, not a multi-factor risk model.
4. **Statistical power.** 143 design months and 36 holdout months are dominated by a few macro regimes (post-GFC low-rate bull market, 2022 inflation/value rotation, 2023–2024 mega-cap AI leadership). CAPM alpha vs SPY is not adjusted for value, size, profitability, investment or sector factors. Multiple testing and selection are unavoidable; the trial log and DSR are reported to make them explicit.
5. **Scope.** S&P 500 large caps, 2010–2024 only. Momentum is documented in small caps, international equities, other asset classes and pre-2010 US data; those are untested here. Membership dates come from a third-party dataset, and intra-month changes are only reflected at the next month-end.

**What would strengthen the study:** delisting-complete data (CRSP or equivalent), a multi-factor risk model, borrow-cost and execution data, volatility-managed/crash-protected construction (Barroso & Santa-Clara, 2015; Daniel & Moskowitz, 2016), extending the design back to 1996, and rolling out-of-sample evaluation instead of a single 3-year holdout.

## 8. Conclusion

In the S&P 500 over 2010–2024, classic 12-1 cross-sectional momentum was **not a reliable standalone edge** in this point-in-time, cost-aware test. Design-sample IC was −0.001 (t = −0.08), the Q5−Q1 spread was −0.13%/month, long-only Sharpe was 1.01 versus 1.12 for SPY and 1.05 for equal-weight, and long-short CAGR was −1.89% (Sharpe −0.17). Risk-adjusted and residual variants did not help; the best of 12 grid cells fell back to a 0.49 Sharpe out of sample. The 2022–2024 holdout showed a positive but insignificant IC and long-short return. And roughly a fifth of index member-months — concentrated in the 2010s — lack usable prices, so even these results are conditional on data availability.

The contribution is the reusable, tested infrastructure and an honest negative result: point-in-time universe construction, signal evaluation, cost-aware backtesting, risk metrics, a holdout protocol, a trial log and diagnostic figures that can be applied to the next idea.

## Reproduce

From the repository root, using the project virtual environment:

```bash
pip install -e "libs/quant-core[dev,data]"
python notebooks/momentum_data.py
jupyter nbconvert --to notebook --execute notebooks/01_momentum_research.ipynb --inplace
```

Running the notebook regenerates `notebooks/results/*.csv` and `notebooks/figures/*.png`. Data are cached in `notebooks/data/` (gitignored).

## References

- Jegadeesh, N. & Titman, S. (1993). Returns to Buying Winners and Selling Losers. *Journal of Finance*.
- Daniel, K. & Moskowitz, T. (2016). Momentum Crashes. *Journal of Financial Economics*.
- Barroso, P. & Santa-Clara, P. (2015). Momentum Has Its Moments. *Journal of Financial Economics*.
- Blitz, D., Huij, J. & Martens, M. (2011). Residual Momentum. *Journal of Empirical Finance*.
- Bailey, D. & López de Prado, M. (2014). The Deflated Sharpe Ratio. *Journal of Portfolio Management*.
- Membership data: fja05680, [sp500](https://github.com/fja05680/sp500).
