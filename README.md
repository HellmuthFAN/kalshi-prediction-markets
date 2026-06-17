# Kalshi Prediction-Market Mispricing — "Mention" Markets

Quantitative research into pricing inefficiencies on [Kalshi](https://kalshi.com)
political **"mention" markets** — contracts on whether a politician says a given word
in an upcoming speech. All data is pulled from Kalshi's **public** trade API.

---

## Findings

### 1. Adjusted-odds engine
Scraped 30,000+ word-mention contracts via the Kalshi API and built adjusted
pre-speech odds, benchmarked against live market prices.
`src/kalshi_mention_pull.py`, `src/kalshi_quote_pull.py`, `src/kalshi_mention_analyze.py`,
`src/kalshi_quote_leads.py` → `results/phrase_odds_adjusted_v2.xlsx`

### 2. Cointegration hedging across correlated words
Hedged correlated word markets by tracking the implied probabilities of co-occurring
words. `src/trump_themes_chains.py` → `results/trump_phrase_correlations_80pct.xlsx`

### 3. Liquidity edge
Low-liquidity words carried higher variance — and thus more tradable mispricing.
`src/kalshi_quote_analyze.py`

### 4. Favourite–longshot bias
Low-odds contracts were more crowded and overpriced than high-odds ones (fee/tax drag +
retail behaviour), measured as `β = Cov(price, profit) / Var(price)`.
`src/kalshi_bias_scan.py`, `src/kalshi_bias_scan2.py`, `src/cov_var_kalshi.py`

---

## Layout

```
src/        data-pull + analysis scripts (Python, Kalshi public API)
analysis/   charts (filenames describe each chart)
data/       input datasets
results/    analysis output workbooks
```

### analysis/ — what each chart shows
| File | Shows |
|------|-------|
| `favourite_longshot_bias_geometry.png` | Variance / covariance / slope decomposition of the favourite–longshot bias |
| `favourite_longshot_bias_by_market_group.png` | Bias gradient across market groups |
| `bias_in_30min_event_windows.png` | Bias measured over 30-minute windows |
| `pre_speech_odds_vs_actual_calibration.png` | Pre-speech implied odds vs. realised word-say rate |
| `pre_speech_calibration_t20min.png` | Same calibration at a t-20-minute lead |
| `quote_calibration_t30min.png` | Bid/ask-quote calibration at a t-30-minute lead |
| `bidask_quote_calibration.png` | Calibration using bid/ask mid-quotes |
| `politician_market_calibration.png` | Calibration for politician/official mention markets |
| `volume_by_probability_liquidity.png` | Traded volume by contract probability (liquidity profile) |
| `mention_word_frequency.png` | Frequency of words across mention markets |
| `trump_theme_bridge_word_chains.png` | Thematic "bridge-word" implication chains |
| `trump_themes_overview.png` | Overview of Trump speech themes |
| `trump_overall_word_frequency.png` | Overall Trump word frequency |
| `trump_speech_word_frequency.png` | Per-speech word frequency |
| `trump_speech_timeline_mar_may_2026.png` | Trump speech timeline, Mar–May 2026 |

### data/
| File | Contents |
|------|----------|
| `all_trades.csv.gz` | Full Kalshi market trade history (gzipped — `gunzip` to use; 110 MB uncompressed) |
| `pre_speech_outcomes_clean.csv` | Cleaned per-word pre-speech outcomes dataset |

### results/
| File | Contents |
|------|----------|
| `trump_phrase_correlations_80pct.xlsx` | Phrase co-occurrence, P(B\|A) and lift; 80%-confidence implication rules |
| `phrase_odds_adjusted_v2.xlsx` | Per-phrase raw vs. rank-adjusted hit rate, Brier score, and price mean/std |

## Running

```bash
pip install -r requirements.txt
python src/kalshi_bias_scan2.py     # re-pulls live settled markets from the public API
python src/cov_var_kalshi.py        # regenerates the favourite-longshot bias chart
```

## Tech

Python · NumPy · pandas · SciPy · Matplotlib · openpyxl · Kalshi public trade API
