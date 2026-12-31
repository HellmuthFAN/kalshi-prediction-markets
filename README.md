# Kalshi "Mention" Markets: are the odds right?

On [Kalshi](https://kalshi.com) you can trade on whether a politician will say a particular word in an
upcoming speech. This project collects those markets from Kalshi's public API and asks whether the
prices match what was actually said.

![Six word markets from one speech, with prices moving as it is delivered](docs/media/odds_race.gif)

*Real trades from the 1 April 2026 Address to the Nation. NATO was priced at 91¢ just before the
speech and was never said. "Stock Market" was priced at 20¢ and was.*

**New here?** Read [how it works](#how-a-mention-market-works) below and keep the
[glossary](docs/glossary.md) open.

| Guide | What is in it |
|---|---|
| [Glossary](docs/glossary.md) | Every market, statistics and code term in plain English |
| [Scrapers](docs/scrapers.md) | Each scraper: what it requests, how it works, how to run it |
| [Findings and methods](docs/findings.md) | Results, formulas, known problems, and the full chart gallery |
| [Data dictionary](docs/data-dictionary.md) | Every file and column |

## How a mention market works

![One contract from opening to payout](docs/media/market_anatomy.png)

1. Kalshi lists one **YES/NO contract** per word, such as "NASA / Moon".
2. Traders set the price. A YES price of 58¢ means the market sees roughly a **58% chance**.
3. If the word is said, YES pays **$1**. If not, it pays **$0**.

If prices are fair, words priced at 58¢ should be said about 58% of the time. Checking that is called
**calibration**, and it is the core of this project.

## What the data shows

These results come from the data committed here: 1,190 word contracts across 41 Trump events,
19 March to 20 May 2026. Six contracts have no pre-speech price, which leaves 1,184 for pricing tests.

### 1. Pre-speech prices were close to fair

<img src="docs/media/calibration.png" width="560" alt="Calibration curve close to the 45 degree line, with 95% intervals">

The average contract was priced at 46.7¢, and 48.2% of the words were said. That gap is within
sampling noise.

### 2. A hint of favourite–longshot bias

Cheap words (under 25¢) were said a little **less** often than priced, and expensive words (over 75¢)
a little **more** often. The bias slope is +0.06 just before the speech, with a 95% interval of −0.01
to +0.13, so it could be zero. An hour earlier it is +0.10 (+0.03 to +0.17).
[Details](docs/findings.md#2-favouritelongshot-bias)

### 3. Quiet markets were not worse priced

<img src="docs/media/liquidity_vs_error.png" width="620" alt="Brier score by number of pre-speech trades">

The most heavily traded words had the **largest** pricing errors in this sample. Much of that is
because they also tended to be the more uncertain words.
[Details](docs/findings.md#3-liquidity)

### 4. Some words travel together

<img src="docs/media/cooccurrence_heatmap.png" width="620" alt="Heatmap of how often pairs of words are said in the same speech">

The sample sizes are small, so this is a description rather than a trading rule.
[Details](docs/findings.md#4-word-co-occurrence)

> [!IMPORTANT]
> Some older charts in `analysis/` estimated the speech start with a rule that often fired hours too
> early. The scripts are fixed, but those charts have not been redrawn. Read
> [the speech-start problem](docs/findings.md#the-speech-start-problem) before relying on their
> "10 minutes before" labels.

## How the data is collected

![The five stages of the mention scraper](docs/media/scraper_flow.gif)

```mermaid
flowchart LR
    API[("Kalshi public API")]
    API --> M[kalshi_mention_pull.py]
    M --> R[/kalshi_mention_raw.json/]
    R --> Q[kalshi_quote_pull.py]
    R --> Q2[kalshi_quote_pull2.py]
    API --> Q & Q2
    R --> A1[kalshi_mention_analyze.py]
    Q --> A2[kalshi_quote_analyze.py]
    Q2 --> A3[kalshi_quote_leads.py]
    A1 & A2 & A3 --> C[["calibration charts"]]
```

There are eight data-pull scripts. None needs an API key. The [scraper guide](docs/scrapers.md)
covers each one, including the setup they need first.

## Quick start

```bash
git clone https://github.com/HellmuthFAN/kalshi-prediction-markets.git
cd kalshi-prediction-markets
pip install -r requirements.txt

python src/make_docs_media.py               # rebuild every chart and GIF in docs/media
python src/make_docs_media.py calibration   # or just one
```

This works offline from the committed data. The scrapers need an internet
connection that can reach Kalshi: see [before you run anything](docs/scrapers.md#before-you-run-anything).

Load the data yourself:

```python
import pandas as pd

words  = pd.read_csv("data/pre_speech_outcomes_clean.csv")   # one row per word per speech
trades = pd.read_csv("data/all_trades.csv.gz")               # 857,311 trades; pandas unzips it
```

## Repository layout

```
src/        scrapers, analysis scripts, and make_docs_media.py
data/       word outcomes and trade history
results/    Excel workbooks: adjusted phrase odds, phrase co-occurrence
analysis/   original charts (explained in docs/findings.md)
docs/       guides, plus docs/media for the charts and GIFs above
```

## Disclaimer

A personal research project, not affiliated with Kalshi and not financial advice. Returns quoted here
ignore trading fees unless stated, and past prices do not predict future ones.

Licensed under [MIT](LICENSE).
