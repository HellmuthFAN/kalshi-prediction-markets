# Kalshi Prediction-Market Mispricing — "Mention" Markets

Quantitative research into pricing inefficiencies on [Kalshi](https://kalshi.com)
political **"mention" markets** — contracts on whether a politician says a given word
in an upcoming speech. All data is pulled from Kalshi's **public** trade API.

---

## Resume points → the files that implement them

### 1. Adjusted-odds engine
*Scraped 33,000+ word-mention contracts via the Kalshi API and built adjusted
pre-speech odds, benchmarked against live market prices.*
- **Scraping:** `src/kalshi_mention_pull.py`, `src/kalshi_quote_pull.py`, `src/kalshi_quote_pull2.py`
- **Pre-speech odds (t-10 / 20 / 30):** `src/kalshi_mention_analyze.py`, `src/kalshi_mention_analyze_t20.py`, `src/kalshi_quote_leads.py`
- **Output:** `results/phrase_odds_adjusted_v2.xlsx`, `results/phrase_odds_summary.xlsx`
- **Plots:** `results/kalshi_mention_calibration.png`, `results/kalshi_quote_calibration.png`, `results/kalshi_quote_t30.png`

### 2. Cointegration hedging across correlated words
*Hedged correlated word markets by tracking the implied probabilities of
co-occurring words.*
- **Co-occurrence / P(B|A) / lift:** `results/trump_phrase_correlations_clean.xlsx`, `results/trump_phrase_correlations_80pct.xlsx`, `results/trump_phrase_correlations_62.xlsx`
- **Bridge-word map:** `src/trump_themes_chains.py` → `results/trump_themes_chains.png`

### 3. Liquidity edge
*Low-liquidity words carried higher variance — and thus more tradable mispricing.*
- **Quote/spread analysis:** `src/kalshi_quote_analyze.py`
- **Volume vs probability:** `results/kalshi_volume_by_prob.png`

### 4. Favourite–longshot bias
*Low-odds contracts were more crowded and overpriced than high-odds ones (fee/tax
drag + retail behaviour); measured as `β = Cov(price, profit) / Var(price)`.*
- **Bias scan:** `src/kalshi_bias_scan.py`, `src/kalshi_bias_scan2.py`
- **Geometry (var / cov / slope):** `src/cov_var_kalshi.py` → `results/cov_var_kalshi.png`
- **Gradient + summaries:** `results/kalshi_bias_gradient.png`, `data/kalshi_bias_summary.json`, `data/kalshi_bias_summary2.json`

### 5. Event study — Trump gaggles
*Researched how Trump press gaggles shifted the odds, timing entries around speech
events.*
- **Speech / word-frequency analysis:** `src/trump_speeches_plot.py`, `src/trump_wordfreq.py`, `src/trump_speech_wordfreq.py`, `src/trump_2026_presentation.py`
- **30-minute event windows:** `src/kalshi_30min_pull.py`, `src/kalshi_30min_analyze.py`, `src/kalshi_30min_v2.py` → `results/kalshi_bias_30min.png`

---

## Layout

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

> Large raw API dumps (50 MB+) are excluded from version control — they regenerate from
> the `*_pull.py` scripts. Scripts use local paths; adjust as needed.

## Tech

Python · NumPy · pandas · SciPy · Matplotlib · openpyxl · Kalshi public trade API
