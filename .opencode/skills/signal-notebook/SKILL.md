---
name: Signal Research Notebook
description: Create, extend, or review a reproducible quantitative signal research notebook in this repository. Use for any signal family (momentum, value, quality, reversal, low volatility, composite, ML-based, etc.), covering data contracts, point-in-time handling, IC/quintile evaluation, cost-aware backtests, robustness, holdout, trial logging and honest limitations.
---

# Signal Research Notebook

Use this skill when asked to create, extend or review a signal research notebook in this repository. Keep the workflow **signal-agnostic**: do not assume prices are the only input, and do not copy momentum-specific choices into other studies without checking they fit.

## Inspect first

1. Read `notebooks/01_momentum_research.ipynb` (or the closest existing study) for layout and conventions.
2. Read the relevant APIs in `libs/quant-core/quant_core/` and any existing helpers in `notebooks/*_data.py`.
3. Check what cached or downloadable data actually exists before promising results. A notebook that documents a missing-data blocker is preferable to one that fabricates data or ignores bias.
4. Confirm whether `quant_core` already provides the signal, evaluation, portfolio, backtest and risk functions you need.

## Pin down the study design

Ask only for what is material and not already specified; otherwise use sensible repo defaults and state them clearly. Capture:

- Hypothesis and signal definition: formula/input, economic rationale, direction (higher = more attractive), and how it is computed using only information available at the decision date.
- Universe: point-in-time membership source and how missing constituents are handled.
- Data: sources, adjustments, caching location, and whether the data is point-in-time or has lookahead/survivorship risk.
- Timing: decision date, return window, rebalance frequency and holding period. Use the repo convention that weights decided at date `t` earn the next period's return (`run_backtest` shifts weights internally).
- Benchmarks and portfolio variants: e.g. long-only, long-short, equal-weight universe and a market benchmark where meaningful.
- Costs: baseline one-way cost and sensitivity grid; state what is excluded (borrow, financing, taxes, market impact) and risk-free-rate assumption.
- Design/holdout split and parameter trials. List trials up front and keep the holdout untouched until the final evaluation.

If required data cannot be obtained point-in-time, record the limitation and its expected direction; do not silently substitute a survivorship-biased universe or invent values.

## Build the notebook

- Use the `ipynb_*` tools for notebook work: `ipynb_inspect`/`ipynb_read` before editing, `ipynb_create` for a new notebook, `ipynb_edit`/`ipynb_cell_*` for cell changes, `ipynb_run` for execution, `ipynb_outputs` for outputs, and `ipynb_clean`/`ipynb_state`/`ipynb_repro` for validation.
- Name new notebooks `notebooks/NN_<signal>_research.ipynb`, using the next two-digit prefix (for example `02_value_research.ipynb`). Ask if the intended filename or universe is unclear.
- Follow [`references/notebook-structure.md`](references/notebook-structure.md) for the standard sections and conventions.
- Represent a signal as a `date × ticker` DataFrame. Keep implementation consistent with `quant_core` conventions and document any helper the notebook introduces.
- Reuse `quant-core` for forward returns, IC, quintiles, portfolio weights, backtests, risk metrics and membership handling. Do not reimplement those formulas in notebook cells.
- If a signal generator is missing, prototype the minimal signal function in the notebook for research. If it proves reusable, flag that it should be promoted to `libs/quant-core/quant_core/signals.py` with unit tests; add it there when the task covers library promotion.
- Make code reproducible: sorted/stable inputs, fixed seeds if any randomness, no reliance on hidden kernel state, and a clean run from top to bottom.
- Save generated tables under `notebooks/results/` and figures under `notebooks/figures/`, prefixed with the study slug to avoid collisions. Keep downloads/caches under `notebooks/data/` (gitignored).
- Keep notebook outputs and prose honest: report actual executed numbers, negative/weak results, trial counts, costs and coverage caveats. Never use placeholders as if they were results.

## Validate and finish

- Run the notebook from a clean kernel with `ipynb_run` (`mode="all"`), then fix all errors and rerun until clean.
- Inspect with `ipynb_inspect`, check for stale/out-of-order execution with `ipynb_state`, and run `ipynb_repro` to catch reproducibility issues. `ipynb_doctor` helps if Python/Jupyter dependencies are missing.
- Confirm that outputs are saved, generated files exist, the coverage table uses the actual data, and every tried configuration appears in the trial log.
- Work through [`references/validation-checklist.md`](references/validation-checklist.md) before reporting completion.
- In the final response, summarise the real results, outputs created, key assumptions and limitations. If asked, also draft/update a research note under `docs/research/`.
