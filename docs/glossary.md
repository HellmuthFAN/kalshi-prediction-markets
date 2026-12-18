# Glossary

[Market terms](#market-terms) · [Prices and trading](#prices-and-trading) ·
[Statistics](#statistics) · [Timing](#timing) · [Code and API](#code-and-api)

![One contract from opening to payout](media/market_anatomy.png)

## Market terms

| Term | Meaning |
|---|---|
| **Prediction market** | A place to trade contracts that pay out depending on a real event. |
| **Kalshi** | The US prediction market exchange this data comes from. |
| **Mention market** | A market on whether someone says a given word or phrase in a given speech, interview or call. |
| **Contract** | One YES or NO bet. The winning side pays $1 and the losing side pays $0. |
| **Series** | A recurring family of markets, such as `KXTRUMPMENTION`. |
| **Event** | One occasion in a series, usually one speech: `KXTRUMPMENTION-26APR01`. |
| **Market** | One question within an event, here one word: `KXTRUMPMENTION-26APR01-NASA`. |
| **Ticker** | The ID of a series, event or market. |
| **Phrase** | The word or words that count. "Gas / Gasoline" resolves YES if either is said. "Iran (5+ times)" needs five mentions. |
| **Settle / resolve** | When Kalshi declares the result and pays out. |
| **Outcome** | The result. In the data, `outcome_yes` is 1 if the word was said and 0 if not. |

## Prices and trading

| Term | Meaning |
|---|---|
| **YES price** | Cost of a contract that pays $1 if the word is said. Here, YES and NO trade prices add up to $1. |
| **Implied probability** | The chance suggested by the price: 58¢ is about 58%. |
| **Bid** | The highest price a buyer is offering. |
| **Ask** | The lowest price a seller will accept. |
| **Spread** | Ask minus bid. A wide spread means trading is expensive and the "true" price is unclear. |
| **Mid-quote** | Halfway between bid and ask. Often fairer than the last trade in a quiet market. |
| **Last trade** | The most recent price someone paid. It can be out of date. |
| **Volume** | Number of contracts traded. |
| **Liquidity** | How easily you can trade without moving the price. This project uses trade count as a rough stand-in. |
| **Taker** | The trader who accepts a price already on offer. `taker_side` says whether they took YES or NO. |
| **Longshot** | A cheap, unlikely contract. Here, under 25¢. |
| **Favourite** | An expensive, likely contract. Here, over 75¢. The charts call these "dear". |
| **Return / profit** | Payout minus price. A 30¢ YES that wins makes 70¢; one that loses costs 30¢. Fees are not included. |
| **Edge** | An average profit you could expect because the price is wrong, after costs. |
| **Hedge** | A second position that offsets the risk of the first. |

## Statistics

| Term | Meaning |
|---|---|
| **Calibration** | Whether things priced at X% happen X% of the time. |
| **Calibration curve** | Price on one axis, actual frequency on the other. Fair prices sit on the 45° line. Below it, YES was overpriced. Above it, YES was underpriced. |
| **Favourite–longshot bias** | A common pattern in betting where longshots are overpriced and favourites are underpriced. |
| **Bias slope (`b`)** | `Cov(price, outcome) / Var(price) − 1`. Zero means no tilt, positive means favourite–longshot bias, negative means the reverse. The README once called this β; using profit instead of outcome gives the same number. |
| **Alpha (`α`)** | The intercept of that line: the profit it predicts at a price of zero. |
| **Variance (`Var`)** | How spread out values are. |
| **Covariance (`Cov`)** | Whether two things move together. |
| **Brier score** | Average of `(price − outcome)²`. Lower is better. Always guessing 50% scores 0.25. |
| **Hit rate** | How often the word was said when it was listed. |
| **Confidence interval** | A range of values the data is consistent with. If it includes zero, the effect may not be real. |
| **Wilson interval** | A confidence interval for percentages that works well with small samples. |
| **Bootstrap** | Estimating uncertainty by resampling the data many times. Here whole speeches are resampled, because words in one speech are related. |
| **Co-occurrence** | Two words both said in the same speech. |
| **P(B\|A)** | Chance of B given that A happened. |
| **Lift** | P(B\|A) divided by the overall rate of B. Above 1 means they appear together more than chance. |
| **Cointegration** | Two price series that wander but stay tied together over time. An earlier README used this word for finding 4. No script here tests for it, so the docs say co-occurrence. |
| **Rank-weighted** | An average that counts recent speeches more. Used in `phrase_odds_adjusted_v2.xlsx`. |
| **Selection bias** | A distorted result caused by how the sample was chosen. |
| **Look-ahead bias** | Accidentally using information that was not available at the time. |

## Timing

| Term | Meaning |
|---|---|
| **Speech start** | Estimated from trading, since Kalshi does not publish it. |
| **Anchor (`t`)** | The moment used as speech start in a calculation. |
| **t-10, t-20, t-30** | 10, 20 or 30 minutes before the anchor. |
| **Lead time** | How long before the anchor a price is read. |
| **Settled** | In the scripts, when a winning word reached 99¢ and stayed there. The first one in an event marks the speech start. |
| **Jump** | The older version of that rule: the first minute a winning word reached 90¢. No longer used. |
| **Cliff** | An alternative start estimate in the dataset (`speech_start_cliff_utc`). |
| **Pre-speech price** | The last price before the estimated start. |

## Code and API

| Term | Meaning |
|---|---|
| **API** | A way for programs to request data directly instead of reading web pages. |
| **Endpoint** | One address in an API, such as `/markets`. |
| **Scraper** | Here, a script that downloads data in bulk from the API. |
| **Candlestick** | A summary of prices over a period, one minute in this project. |
| **Pagination / cursor** | Long lists arrive in pages. The cursor is the bookmark for the next page. |
| **Rate limit / HTTP 429** | The server's "slow down" response. |
| **Backoff** | Waiting longer after each failed attempt. |
| **Worker / thread** | One of several downloads running at the same time. |
| **Unix time** | Seconds since 1 January 1970, UTC. |
| **JSON / CSV / gzip** | A nested data format, a plain table format, and file compression. |
