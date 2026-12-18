# Findings and methods

Unless stated otherwise, numbers here are calculated from `data/pre_speech_outcomes_clean.csv`:
1,190 word contracts from 41 Trump events, of which 1,184 have a pre-speech price. Intervals are 95%
bootstraps that resample whole speeches. Fees are not included.

- [1. Calibration](#1-calibration)
- [2. Favourite–longshot bias](#2-favouritelongshot-bias)
- [3. Liquidity](#3-liquidity)
- [4. Word co-occurrence](#4-word-co-occurrence)
- [5. When trading happens](#5-when-trading-happens)
- [The speech-start problem](#the-speech-start-problem)
- [Other limits](#other-limits)
- [Chart gallery](#chart-gallery)

## 1. Calibration

**Question:** are words priced at X¢ said X% of the time?

![The calibration curve forming as speeches are added](media/calibration_build.gif)

**Method:** take each word's last price before the speech, sort words into 10¢ buckets, and compare the
average price with how often those words were said.

| Pre-speech price | Words | Average price | Actually said |
|---|---:|---:|---:|
| 0–9¢ | 88 | 4.8¢ | 0.0% |
| 10–19¢ | 152 | 14.6¢ | 14.5% |
| 20–29¢ | 172 | 24.6¢ | 22.1% |
| 30–39¢ | 145 | 34.1¢ | 40.7% |
| 40–49¢ | 129 | 44.0¢ | 45.7% |
| 50–59¢ | 93 | 54.7¢ | 58.1% |
| 60–69¢ | 84 | 64.8¢ | 69.0% |
| 70–79¢ | 95 | 74.6¢ | 78.9% |
| 80–89¢ | 124 | 84.4¢ | 85.5% |
| 90–99¢ | 102 | 94.8¢ | 98.0% |

**Result:** close to fair. The average return from buying every YES is +1.6¢ per contract, with an
interval of −1.7¢ to +4.7¢.

<img src="media/phrase_price_vs_said.png" width="640" alt="Average price and hit rate for the 16 most-listed phrases">

## 2. Favourite–longshot bias

**Question:** are cheap words overpriced and expensive words underpriced?

```
b = Cov(price, outcome) / Var(price) − 1
```

`b = 0` means no tilt. `b > 0` means favourite–longshot bias.

| Price taken | Words | `b` | 95% interval | Return under 25¢ | Return over 75¢ |
|---|---:|---:|---|---:|---:|
| Just before speech | 1,184 | +0.059 | −0.011 to +0.126 | −2.5¢ | +2.8¢ |
| 60 minutes before | 1,146 | +0.102 | +0.034 to +0.167 | −4.3¢ | +3.6¢ |

**Result:** the direction fits the classic bias at both times, but only the 60-minute estimate is
clearly above zero. These returns assume you can trade at the last price. The quote charts show average
spreads above 20¢ before the anchor, which would wipe out gains of this size.

**Across all of Kalshi**, the earlier scan found slopes from +0.073 (Financials) to −0.050
(Entertainment), with the three mention groups between +0.022 and +0.025:

![Bias slope by market category](../analysis/favourite_longshot_bias_by_market_group.png)

That scan uses the last traded price, which is often set after the result is known. Its title says
100,460 markets, while the group counts on the chart add up to 38,389.

**The geometry.** This chart explains the formula visually. Its ten points are **made-up example
values**, not measured data:

![Variance, covariance and slope drawn as areas](../analysis/favourite_longshot_bias_geometry.png)

## 3. Liquidity

**Question:** are thinly traded words priced worse?

![Brier score by number of pre-speech trades](media/liquidity_vs_error.png)

**Result:** not here. The less-traded half had a *lower* Brier score by 0.037 (interval 0.013 to 0.061).

Words priced near 50¢ naturally score worse, and busy markets had more genuinely uncertain words. After
subtracting the error expected from price alone, the gap shrinks to 0.014 and its interval includes
zero. So the honest summary is **no clear link**.

Earlier versions of the README said low-liquidity words carried more tradable mispricing. The committed
data does not support that. Wide spreads in quiet markets are real, but they are a cost to the trader.

## 4. Word co-occurrence

**Question:** if one word is said, does another become more likely?

<img src="media/cooccurrence_heatmap.png" width="680" alt="Heatmap of how often pairs of words are said in the same speech">

The heatmap uses only speeches where **both** words were listed. The full set of pairs is in
`results/trump_phrase_correlations_80pct.xlsx`.

**Careful with the workbook's `lift` column.** It divides by all 41 speeches, including those where a
phrase was not listed at all, which changes the result. For Biden and Democrat:

| | Workbook (all 41 speeches) | Both listed (30 speeches) |
|---|---:|---:|
| P(Democrat \| Biden) | 60% | 79% |
| Overall rate of Democrat | 51% | 67% |
| Lift | 1.17 | 1.18 |

Here the lift barely changes, but for phrases that are rarely listed it can differ a lot. Many "100%"
rules also rest on four to eight speeches, and with about 3,000 pairs checked, some will look perfect
by luck.

No script here tests cointegration or a hedging strategy. The bridge-word chart is a hand-written map
of themes, not output from the data.

## 5. When trading happens

![Trades per five minutes around speech start](media/trade_timing.png)

Activity climbs in the last hour and peaks in the first ten minutes of the speech. This uses the 27
events that appear in both data files.

## The speech-start problem

Every "before the speech" price depends on knowing when the speech began, and Kalshi does not publish
that.

### The old rule

The scripts used to take the first minute that **any winning word reached 90¢**. But a near-certain word
can trade above 90¢ many hours early:

![The old 90 cent rule firing long before the speech](media/anchor_problem.gif)

Replaying it on the 27 events with committed trades:

- It fired more than 10 minutes before the dataset's speech start in **26 of 27** events.
- The median was about **14 hours** early.
- It created **selection bias**. Before that moment no winning word has reached 90¢ yet, so any word
  priced that high must be a loser. Expensive words looked worse than they were.

### The new rule

The scripts now take the first minute that a winning word reaches **99¢ and stays there** until its
market closes. A word that touches 99¢ early and falls back no longer counts. The rule is in
[`src/utils/speech.py`](../src/utils/speech.py).

On the same 27 events it lands within 5 minutes of the dataset's start in **25**. Of the other two:

- **11 May** is about 50 minutes earlier. Five words settled within four minutes there, so the dataset's
  start may be the late one.
- **28 April** is 17 minutes later. The dataset had no resolution trade to use and fell back on volume.

### What it changes

| Same trades, price 10 min before the start | Words | `b` | Return over 75¢ |
|---|---:|---:|---:|
| Old rule: first winner at 90¢ | 233 | −0.074 | −4.9¢ |
| **New rule: first winner to settle at 99¢** | 805 | +0.095 | +3.6¢ |
| Dataset's speech start | 805 | +0.075 | +2.8¢ |

The first two rows come from running `kalshi_mention_pull.py` and `kalshi_mention_analyze.py`, before and
after the change, on one-minute prices rebuilt from the committed trades.

> [!WARNING]
> The charts in `analysis/` marked † **still use the old rule**. Their source files are not in this repo,
> so redrawing them needs a fresh download from Kalshi. The old rule probably explains why they show
> expensive words losing money (−5.2% at 10 minutes and −7.3% at 20).
>
> For versions that do not use the old rule, see [calibration](media/calibration.png) and
> [price against reality by word](media/phrase_price_vs_said.png). Both use only the committed Trump data.
> The bid/ask charts have no replacement, because the committed data has no quotes.

### What is still uncertain

**The new rule looks backwards.** It needs the final prices, so it suits analysis and cannot tell you live
that a speech has begun.

**It is similar to the dataset's own method**, so their agreement is not independent proof. One separate
check supports it. In all 27 events, trading was busier in the 20 minutes after the new start than in
the period from 30 to 10 minutes before it, typically about three times as busy.

**The dataset's own start time is also an estimate.** For 1,145 of 1,190 rows it is 10 seconds before
the first market resolved. A speech normally begins some time before its first listed word, so a few
"pre-speech" prices may come from after it started.

## Other limits

- **One speaker, nine weeks.** The committed data covers Trump from March to May 2026.
- **Words are not independent.** Forty words from one speech are closer to one observation than forty.
- **Two data files, partial overlap.** Trades cover 35 events and outcomes cover 41, with 27 in both.
- **Some trade histories are capped.** Two markets stop at exactly 10,000 trades.
- **Repeated rows.** `all_trades.csv.gz` has 12,272 exact duplicates. With no trade ID, they could be
  real identical fills. `make_docs_media.py` drops them.
- **Hand-entered counts.** The word counts in `trump_wordfreq.py` and `trump_2026_presentation.py` are
  typed into the scripts, so they cannot be re-derived from this repo.

## Chart gallery

Charts marked † use the old 90¢ rule above. "Hand-entered" means the numbers or layout are written in the
script.

### Calibration and bias

| Chart | What it shows | Made by |
|---|---|---|
| <img src="../analysis/pre_speech_odds_vs_actual_calibration.png" width="320" alt="Calibration at 10 minutes"> | **Last trade, 10 min before** † 1,620 words, 83 speeches | `kalshi_mention_analyze.py` |
| <img src="../analysis/pre_speech_calibration_t20min.png" width="320" alt="Calibration at 20 minutes"> | **Last trade, 20 min before** † 1,393 words, 70 speeches | `kalshi_mention_analyze_t20.py` |
| <img src="../analysis/bidask_quote_calibration.png" width="320" alt="Mid-quote calibration at 10 and 20 minutes"> | **Mid-quote, 10 and 20 min before** † Average spread 23.8¢ and 20.9¢ | `kalshi_quote_analyze.py` |
| <img src="../analysis/quote_calibration_t30min.png" width="320" alt="Mid-quote calibration at 30 minutes"> | **Mid-quote, 30 min before** † Median spread 8¢. Right: all three lead times | `kalshi_quote_leads.py` |
| <img src="../analysis/politician_market_calibration.png" width="320" alt="Politician market calibration"> | **Politician markets, first version** † 868 words, 55 speeches, 4 h window | `kalshi_pol_analyze.py` |
| <img src="../analysis/favourite_longshot_bias_by_market_group.png" width="320" alt="Bias by category"> | **Bias by category.** Last traded price | `kalshi_bias_plot.py` |
| <img src="../analysis/bias_in_30min_event_windows.png" width="320" alt="Bias 30 minutes before close"> | **Bias 30 min before close.** 1,273 markets, almost all already near 0¢ or 100¢ | `kalshi_30min_analyze.py` |
| <img src="../analysis/favourite_longshot_bias_geometry.png" width="320" alt="Geometry of the bias formula"> | **The formula as areas.** Example values | `cov_var_kalshi.py` |
| <img src="../analysis/volume_by_probability_liquidity.png" width="320" alt="Volume by price"> | **Volume by price.** Most sits at the extremes, as expected for settled markets | Script not in repo |

### Words and speeches

| Chart | What it shows | Made by |
|---|---|---|
| <img src="../analysis/mention_word_frequency.png" width="320" alt="Implied against actual rate for each word"> | **Price vs reality by word** † Despite the file name, this is not a frequency count. 98 words | `kalshi_words_plot.py` |
| <img src="../analysis/trump_overall_word_frequency.png" width="320" alt="Word counts over 11 speeches"> | **Word counts, 11 speeches.** Hand-entered | `trump_wordfreq.py` |
| <img src="../analysis/trump_themes_overview.png" width="320" alt="Word counts over four 2026 speeches"> | **Word counts, four 2026 speeches.** Hand-entered | `trump_2026_presentation.py` |
| <img src="../analysis/trump_speech_word_frequency.png" width="320" alt="Word counts for one speech"> | **Word counts, one event** (Indiana football visit). From a transcript not in the repo | `trump_speech_wordfreq.py` |
| <img src="../analysis/trump_theme_bridge_word_chains.png" width="320" alt="Theme and bridge word map"> | **Themes and bridge words.** Hand-entered | `trump_themes_chains.py` |
| [Open the timeline](../analysis/trump_speech_timeline_mar_may_2026.png) (very tall) | **Speech timeline, Mar–May 2026.** Hand-entered | `trump_speeches_plot.py` |

### Made for these docs

All from `src/make_docs_media.py`, using only committed data: `market_anatomy`, `calibration`,
`liquidity_vs_error`, `phrase_price_vs_said`, `cooccurrence_heatmap`, `trade_timing` (PNG), and
`odds_race`, `calibration_build`, `scraper_flow`, `anchor_problem` (GIF).
