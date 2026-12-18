# Scrapers

All of the market data comes from Kalshi's public trade API:

```
https://api.elections.kalshi.com/trade-api/v2
```

The scripts only read public data. They need no account or API key and never place orders. They return
JSON from an API rather than parsing web pages, so "scraper" here means "bulk downloader".

![The five stages of the mention scraper](media/scraper_flow.gif)

- [Which scraper do I want?](#which-scraper-do-i-want)
- [Before you run anything](#before-you-run-anything)
- [Run the main pipeline](#run-the-main-pipeline)
- [API endpoints used](#api-endpoints-used)
- [How the scrapers work](#how-the-scrapers-work)
- [Each scraper in detail](#each-scraper-in-detail)
- [Troubleshooting](#troubleshooting)

## Which scraper do I want?

| Script | Collects | Writes | Used by |
|---|---|---|---|
| **`kalshi_mention_pull.py`** | Politician word markets, 24 h of one-minute prices | `kalshi_mention_raw.json` | `kalshi_mention_analyze.py`, `kalshi_mention_analyze_t20.py`, `kalshi_words_plot.py`, both quote scrapers |
| **`kalshi_quote_pull.py`** | Bid and ask 10 and 20 min before the anchor | `kalshi_quote_raw.json` | `kalshi_quote_analyze.py` |
| **`kalshi_quote_pull2.py`** | Every bid/ask change in the 4 h before the anchor | `kalshi_quote_seq.json` | `kalshi_quote_leads.py` |
| **`kalshi_bias_scan2.py`** | Last trade price of settled markets, all categories but sports | `kalshi_bias_raw2.json`, `kalshi_bias_summary2.json` | `kalshi_bias_plot.py` |
| **`kalshi_30min_v2.py`** | Price 30 min before close, top 1,600 markets by volume | `kalshi_30min_raw.json` | `kalshi_30min_analyze.py` |
| `kalshi_pol_pull.py` | Earlier version of the mention scraper, 4 h window | `kalshi_pol_raw.json` | `kalshi_pol_analyze.py` |
| `kalshi_30min_pull.py` | Earlier version of the 30-minute scraper, up to 12,000 markets | `kalshi_30min_raw.json` (same file as v2) | `kalshi_30min_analyze.py` |
| `kalshi_bias_scan.py` | Earlier version of the bias scan | `kalshi_bias_raw.json`, `kalshi_bias_summary.json` | nothing else |

Scripts in bold are the current versions. `kalshi_words_plot.py` is an analysis script, but it also
calls the API, to look up the word behind each ticker.

## Before you run anything

**1. Change the file paths.** The scripts read and write under `C:\Users\Riyan\Downloads\`. From the
repo root, this points them all at a local `work/` folder:

```bash
python - <<'EOF'
from pathlib import Path
Path("work").mkdir(exist_ok=True)
for f in Path("src").glob("*.py"):
    s = f.read_text(encoding="utf-8")
    f.write_text(s.replace("C:\\Users\\Riyan\\Downloads\\", "work/"), encoding="utf-8")
EOF
```

On Windows, save the lines between the `EOF` markers as a `.py` file and run that instead. Always run
the scripts from the repo root afterwards, because `work/` is a relative path.

**2. Create the series cache.** `kalshi_mention_pull.py` and `kalshi_pol_pull.py` expect
`kalshi_series_cache.json`, a saved copy of Kalshi's series list. No script in the repo creates it, so
make it once:

```python
import json, urllib.request

url = "https://api.elections.kalshi.com/trade-api/v2/series"
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
series = json.load(urllib.request.urlopen(req, timeout=60))["series"]
json.dump(series, open("work/kalshi_series_cache.json", "w"))
print(len(series), "series saved")
```

## Run the main pipeline

```bash
python src/kalshi_mention_pull.py      # 1. word markets and prices
python src/kalshi_mention_analyze.py   # 2. calibration at 10 min

python src/kalshi_quote_pull.py        # 3. bid/ask for the same words (needs step 1)
python src/kalshi_quote_analyze.py     # 4. calibration on mid-quotes

python src/kalshi_quote_pull2.py       # 5. full bid/ask history (needs step 1)
python src/kalshi_quote_leads.py       # 6. compare 10, 20 and 30 min
```

The cross-category bias scan is separate:

```bash
python src/kalshi_bias_scan2.py
python src/kalshi_bias_plot.py
```

The mention, politician and quote scrapers print progress as `candles done/total | rate | ETA`. They
make one request per market, so a full run takes a while.

Results will not match the committed charts exactly: each run downloads whatever has settled by then.

## API endpoints used

| Endpoint | Returns | Used for |
|---|---|---|
| `GET /series` | Every series, with ticker, title and category | Finding mention markets |
| `GET /markets?series_ticker=…&status=settled` | Markets in a series, with result, close time and volume | Listing words and whether they were said |
| `GET /events?status=settled&with_nested_markets=true` | Events with their markets inside | Scanning every category at once |
| `GET /series/{series}/markets/{market}/candlesticks` | Price, bid and ask per period | Price history |

Candlestick requests pass `start_ts` and `end_ts` (Unix seconds) and `period_interval=1` for
one-minute bars.

Kalshi's IDs nest. Splitting the market ticker on `-` gives the series, which the candlestick URL
needs:

```
KXTRUMPMENTION            series   Trump mention markets
KXTRUMPMENTION-26APR01    event    one speech, 1 April 2026
KXTRUMPMENTION-26APR01-NASA   market   the word "NASA / Moon"
```

## How the scrapers work

**Pagination.** List endpoints return one page plus a `cursor`. The script sends the cursor back to get
the next page and stops when it is empty or a page limit is reached. The mention scraper reads at most
three pages of 1,000 markets per series, so a very large series could be cut short.

**Retries.** Each request is tried three to five times with a growing wait. Most scripts wait longer on
HTTP 429 ("too many requests"). In the mention and quote scrapers a request that keeps failing returns
nothing and is **skipped without an error**, so compare the final counts with the market total.

**Parallel requests.** Threads download several markets at once: usually 4 for candlesticks and 6 for
listing, with a 0.05 s pause per request in the current mention and quote scrapers.

**Choosing a price.** A minute may have no trades. The script takes the first available of: closing
price, mean, previous price, opening price, then the midpoint of bid and ask.

**Compression.** A price is stored only when it changes, which keeps the JSON small. Analysis scripts
find the price at any moment with a binary search (`bisect`).

**Checkpoints.** Most of the longer pulls rewrite their output as they go, so a crash keeps partial data. They do
not resume: running again starts from the beginning.

**Choosing politician markets.** Series in the "Mentions" category are sorted by keywords in the ticker
and title. Sports, earnings calls and media are filtered out, and what matches a politician keyword
(`TRUMP`, `POWELL`, `DEBATE`…) is kept. A politician missing from the list is missed.

**Estimating speech start.** Kalshi does not publish when a speech begins. The mention scraper records
the first minute each winning word reaches 90¢ (`jump`), and the analysis uses the earliest one in the
event as the start. This often fires far too early. See
[the speech-start problem](findings.md#the-speech-start-problem).

## Each scraper in detail

### `kalshi_mention_pull.py`

1. Reads the series cache and keeps politician series with `MENTION` in the ticker, leaving out
   `DURATION` markets (bets on speech length).
2. Lists every settled market in them.
3. Downloads one-minute candles for the 24 hours before each market closed.

Each output record:

```json
{"ticker": "KXTRUMPMENTION-26APR01-NASA", "event": "KXTRUMPMENTION-26APR01",
 "win": 1, "vol": 12345.0, "seq": [[1775089260, 0.58], [1775091780, 0.99]], "jump": 1775091780}
```

*Values are illustrative.* `win` is 1 if the word was said, `seq` is a list of `[unix time, price]`
changes, and `jump` is the first time a winner reached 0.90.

### `kalshi_quote_pull.py` and `kalshi_quote_pull2.py`

The last trade can be stale in a quiet market. These go back for the **bid and ask** over the same
words. The first keeps two snapshots, 10 and 20 minutes before the anchor. The second keeps every
change over four hours, so any lead time can be tested without downloading again.

### `kalshi_bias_scan2.py`

Pages through up to 140 pages of settled events and keeps markets with a last price of 1–99¢ and volume
of at least 20. It groups them by category, skips sports, and prints the bias slope for each group.

It replaced `kalshi_bias_scan.py`, which asked the API for one category at a time. A comment in the
newer script notes that the API ignored that filter, so treat the first version's groups as unreliable.

The last traded price is often set *after* the answer is known, which makes markets look better
calibrated than they were. The 30-minute scrapers were written to avoid that.

### `kalshi_30min_v2.py`

Takes Financials, Economics, Mentions and Politics markets with volume of at least 100, keeps the 1,600
largest, and reads the price 30 minutes before each one closed. `kalshi_30min_pull.py` is the earlier,
larger version. Both write the **same file**, so the second one you run overwrites the first.

## Where the committed data came from

The files in `data/` are Kalshi trades and outcomes, but the scripts that built them, and the two
workbooks in `results/`, are **not in this repo**. The scrapers above produce the JSON files behind the
charts in `analysis/`, not the CSVs.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `FileNotFoundError: C:\Users\Riyan\...` | Paths not changed yet. See [step 1](#before-you-run-anything) |
| `FileNotFoundError: ...kalshi_series_cache.json` | Series cache missing. See [step 2](#before-you-run-anything) |
| `FileNotFoundError: ...kalshi_mention_raw.json` | Run `kalshi_mention_pull.py` first |
| Every request times out, or 0 markets are found | Some networks and countries block Kalshi. Check whether kalshi.com opens in a browser |
| Many HTTP 429 responses | Lower `max_workers` or raise the `time.sleep` value |
| A field is missing, or prices are all `None` | The API may have changed. These scripts were last changed in June 2026 |

Please keep request rates modest and follow Kalshi's terms of use.
