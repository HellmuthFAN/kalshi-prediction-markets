# Kalshi Prediction-Market Mispricing — "Mention" Markets

Quantitative research into pricing inefficiencies on [Kalshi](https://kalshi.com)
political **"mention" markets** — contracts on whether a politician says a given word
in an upcoming speech. All data is pulled from Kalshi's **public** trade API.

---

## What it does

- **Adjusted-odds engine** — scrapes 33,000+ word-mention contracts via the Kalshi API
  and builds *adjusted pre-speech odds* for each word, benchmarked against the live
  market price to flag rich/cheap contracts.
- **Cointegration hedging** — hedges positions across correlated word markets by
  tracking the implied probabilities of co-occurring words.
- **Liquidity edge** — low-liquidity words carry higher variance, and therefore more
  tradable mispricing than heavily-traded words.
- **Favourite–longshot bias** — low-odds contracts are systematically more crowded and
  overpriced than high-odds ones, driven by fee/tax drag and retail behaviour. The bias
  is measured as `β = Cov(price, profit) / Var(price)`.
- **Event study** — quantifies how Trump press gaggles and speeches shift the odds,
  timing entries around those events.

Supporting analysis: phrase **correlation baskets** (co-occurrence, lift, conditional
probability) and a **hit-rate inefficiency ranking** (raw vs. rank-adjusted hit rate,
Brier score, and coefficient of variation of the traded price).

## Repository layout

```
src/        data-pull + analysis scripts (Python, Kalshi public API)
results/    calibration plots, bias charts, and Excel workbooks of findings
data/       price-history CSVs, speech text, and small summary JSON
```

## Running

```bash
pip install -r requirements.txt
python src/kalshi_bias_scan2.py     # re-pulls live settled markets from the public API
python src/cov_var_kalshi.py        # regenerates the favourite-longshot bias visualisation
```

> Large raw API dumps (50 MB+) are intentionally excluded from version control — they
> regenerate from the `*_pull.py` scripts. Scripts use local paths; adjust as needed.

## Tech

Python · NumPy · pandas · SciPy · Matplotlib · Kalshi public trade API
