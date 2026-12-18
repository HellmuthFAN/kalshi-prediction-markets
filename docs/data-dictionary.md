# Data dictionary

Unfamiliar term? See the [glossary](glossary.md). All times are UTC.

| File | One row is | Rows |
|---|---|---:|
| [`data/pre_speech_outcomes_clean.csv`](#pre_speech_outcomes_cleancsv) | one word in one speech | 1,190 |
| [`data/all_trades.csv.gz`](#all_tradescsvgz) | one trade | 857,311 |
| [`results/phrase_odds_adjusted_v2.xlsx`](#phrase_odds_adjusted_v2xlsx) | one phrase | 349 |
| [`results/trump_phrase_correlations_80pct.xlsx`](#trump_phrase_correlations_80pctxlsx) | one pair of phrases | 3,038 in `all_pairs` |

The two CSVs join on `market_ticker`. They share 820 markets across 27 events. The scripts that built
these four files are not in the repo, so some descriptions below are inferred from names and values and
say so.

## pre_speech_outcomes_clean.csv

41 events, 19 March to 20 May 2026.

| Column | Meaning |
|---|---|
| `event_ticker` | Kalshi ID of the speech |
| `event_date` | Date in the event's ticker. The speech can fall on a later UTC date |
| `event_title` | Kalshi's question, e.g. "What will Trump say during his Address to the Nation?" |
| `market_ticker` | Kalshi ID of this word's market |
| `phrase` | The word or words that count |
| `speech_start_utc` | Estimated start of the speech |
| `speech_start_method` | `resolution_minus_10s`: 10 s before the first market resolved (1,145 rows). `volume_cliff_fallback`: backup estimate (45 rows) |
| `first_resolution_trade_utc` | Time of the first trade treated as a resolution. Empty for the fallback rows |
| `speech_start_cliff_utc` | Alternative start estimate, by name from a jump in volume |
| `speech_start_threshold_utc` | Alternative start estimate, by name from a threshold |
| `speech_start_minus_60min_utc` | `speech_start_utc` minus one hour |
| `pre_speech_yes` | **YES price just before the speech, in dollars.** The main price used in the docs |
| `pre_speech_no` | 1 minus `pre_speech_yes` |
| `pre_speech_yes_cliff` | YES price at the cliff estimate |
| `pre_speech_yes_threshold` | YES price at the threshold estimate |
| `pre_speech_minus_60min_yes` | YES price one hour before |
| `yes_drift_cliff_vs_minus60` | `pre_speech_yes_cliff` minus `pre_speech_minus_60min_yes` |
| `speech_end_utc` | Estimated end |
| `speech_end_method` | `close_time` (812 rows) or `volume_drop` (378 rows) |
| `speech_duration_min` | Estimated length in minutes |
| `final_yes` | Last YES price, normally 0.01 or 0.99 |
| `outcome_yes` | **1 if the word was said, 0 if not** |
| `n_trades` | Trades in the market. Capped at 10,000 |
| `n_trades_pre_speech` | Trades before the estimated start |
| `n_trades_pre_minus60` | Trades more than an hour before the start |

Some prices are missing, including six in `pre_speech_yes`.

## all_trades.csv.gz

35 events, 1,093 markets. About 113 MB uncompressed. `pandas.read_csv` opens it directly.

| Column | Meaning |
|---|---|
| `event_ticker`, `event_date`, `market_ticker`, `phrase` | As above |
| `created_time` | When the trade happened |
| `yes_price_dollars` | YES price, 0.01 to 0.99 |
| `no_price_dollars` | NO price. Always 1 minus the YES price |
| `count_fp` | Contracts traded. Can be fractional |
| `taker_side` | Side bought by the taker, `yes` or `no` |
| `taker_outcome_side` | Identical to `taker_side` in every row |

There are 12,272 exact duplicate rows and no trade ID to tell whether they are errors.

## phrase_odds_adjusted_v2.xlsx

One sheet, `Adjusted Phrase Odds`. "Rank weighted" means recent speeches count for more. The workbook
covers more speeches than the CSV above, so counts will not match.

| Column | Meaning |
|---|---|
| `Phrase` | The word or words |
| `Times Repeated` | How many times it was listed |
| `Outcome YES (#)`, `Outcome NO (#)` | Times said, times not said |
| `Raw Avg Pre-Speech Yes %` | Simple average pre-speech price. Stored as a fraction, 0.39 = 39% |
| `Raw Hit Rate %` | Percent of times it was said, 0 to 100 |
| `Adj Pre-Speech Yes % (Rank Weighted)` | Weighted price, as a fraction |
| `Adj Hit Rate % (Rank Weighted)` | Weighted hit rate, 0 to 100 |
| `Brier Score (Rank Weighted)` | Weighted pricing error. Lower is better |
| `Adj Trade Mean Yes Price (Rank Weighted)` | Weighted average trade price |
| `Adj Trade Std Dev Yes Price (Rank Weighted)` | Weighted price volatility |

> **Watch the units:** the price columns are fractions and the hit-rate columns are percentages, even
> though both have `%` in the name.

The phrase "Event does not qualify" is a Kalshi housekeeping market, not a word. Exclude it.

## trump_phrase_correlations_80pct.xlsx

Based on 41 speeches.

| Sheet | Rows | Contents |
|---|---:|---|
| `README` | | The workbook's own notes |
| `all_pairs` | 3,038 | Every pair said together at least once |
| `strong_pairs` | 338 | Said together at least 3 times |
| `implies_A_to_B_80` | 949 | Pairs where P(B\|A) is at least 80% |
| `implies_B_to_A_80` | 988 | Pairs where P(A\|B) is at least 80% |
| `strong_implications_80` | 38 | Rules of 80% or more with at least 4 trigger speeches |
| `phrase_totals` | 189 | How often each phrase was said |

| Column | Meaning |
|---|---|
| `co_yes_count`, `co_yes_rate` | Speeches where both were said, as a count and as a share of 41 |
| `A_total_yes`, `B_total_yes` | Speeches where each was said |
| `P_B_given_A`, `P_A_given_B` | How often one is said when the other is |
| `lift` | Above 1 means together more than chance. [Read this first](findings.md#4-word-co-occurrence) |
| `trigger`, `follows`, `confidence_pct` | The rule "if trigger, then follows". Stored as a fraction, 1.0 = 100% |

`hit_rate` in `phrase_totals` divides by all 41 speeches, even those where the phrase was not listed, so
it understates how often listed phrases are said.
