# Nifty 9:30 strategy: plan and results

**Tested:** 12 Dec 2025 to 11 Dec 2026, 246 trading days, Nifty 50 spot, 1-minute candles
**Verdict:** Not profitable as it stands. Following the opening direction beats going against it, but only breaks even before costs and loses after them.

# Part 1: Plan

## Question
If Nifty is positive (or negative) in the first 15 minutes, measured from the day's open and not the previous close, is it better to buy or short at 9:30 with a 100-point target and a 50-point stop loss? What is the probability of profit, and how much?

## Data planned
- Nifty 50 spot index, 1-minute candles for the past year, from Upstox's public historical data (no login).
- Yahoo daily Nifty data as an independent cross-check.

## Rules
| Item | Rule |
|---|---|
| Signal | Price at 9:30 compared with the day's **open** (not the previous close) |
| Positive / negative | 9:30 price above / below the open |
| Entry | 9:30, open of the 09:30 candle |
| Long | Target +100, stop loss -50 |
| Short | Target -100, stop loss +50 |
| Neither hit | Exit at 15:15; at 15:00 from 3 Aug 2026, when the Closing Auction Session (CAS) began |
| Both hit in one candle | Counted as a stop loss (this never happened) |
| Cost | 5 points per round trip (assumed) |

Both a long and a short were tested every day.

## Steps planned
1. Download and save the 1-minute candles.
2. For each day, record the open, the 9:30 price and whether the move is positive or negative.
3. Simulate both a long and a short from 9:30 every day.
4. Compare the four cases: positive/negative opening with long/short.
5. Check whether the result could be luck: 95% ranges, and comparison with taking the same side every day.
6. Check steadiness: first half vs second half of the year, and small vs large opening moves.
7. Subtract an assumed 5-point cost and give a verdict: long, short or no trade.

## Checks planned
- Match trading dates and daily open, high and low with Yahoo.
- Look for missing or duplicate minutes.
- Recheck trades against the raw candles.
- Exclude and list special or incomplete sessions.

## Changes made after the plan was approved
- **Time exit:** the plan had 15:15 for all days. It was changed to 15:00 for days from the start of CAS (3 Aug 2026).
- **Probability and size of profit:** added as a separate table, counting profitable time exits as wins.
- **Trade recheck:** instead of a few days by hand, all 492 trades were recalculated separately.

## Dashboard plan (added later)
One offline page to explore the results. It contains price data, so only a results-only version is published:
- Profit chart over the year, and a candle chart for any day with entry, target, stop and exit marked.
- Adjustable rule, target, stop, cost and minimum opening move.
- Target/stop grid for the full year and each half.
- Results by month, weekday and size of opening move, plus a list of every trade.
- Check: the page must give the same result as the Python test for every trade.

# Part 2: Results

## Probability and size of profit
Points per one unit of Nifty, after cost unless stated.

| First 15 min | Trade | Days | Chance of profit | 95% range | Avg win | Avg loss | Avg per trade | Year total | Total before cost |
|---|---|---|---|---|---|---|---|---|---|
| Positive | Long | 121 | 35.5% | 28-44% | +83.4 | -53.6 | -4.9 | -595 | +10 |
| Positive | Short | 121 | 29.8% | 22-38% | +82.2 | -54.0 | -13.5 | -1,632 | -1,027 |
| Negative | Short | 124 | 37.1% | 29-46% | +80.1 | -53.7 | -4.1 | -505 | +115 |
| Negative | Long | 124 | 30.6% | 23-39% | +75.9 | -52.4 | -13.1 | -1,620 | -1,000 |
| Either | Follow the opening | 245 | 36.3% | 31-43% | +81.7 | -53.7 | -4.5 | -1,099 | +126 |
| Either | Go against the opening | 245 | 30.2% | 25-36% | +79.0 | -53.2 | -13.3 | -3,252 | -2,027 |

About 40% of trades must win to break even after costs. The worst losing stretch when following the opening was 1,409 points.

## How trades ended
| Case | Target hit | Stop hit | Time exit |
|---|---|---|---|
| Positive, long | 28.1% | 62.0% | 9.9% |
| Positive, short | 23.1% | 67.8% | 9.1% |
| Negative, short | 26.6% | 61.3% | 12.1% |
| Negative, long | 19.4% | 64.5% | 16.1% |

## What to do
- **Positive at 9:30:** don't short. Long is the better side, but not profitable by itself.
- **Negative at 9:30:** don't buy. Short is the better side, but not profitable by itself.

The gap between following and going against the opening could still be luck, because the ranges overlap.

## Was it steady?
Total points **before cost**; the second half starts 16 Jun 2026.

| Case | First half | Second half |
|---|---|---|
| Positive, long | -265 | +276 |
| Negative, short | +274 | -159 |

Neither case made money in both halves.

## Idea to test next: large opening moves only
Total points **after cost**, split at the median opening move of 43.75 points.

| Case | Small move | Large move |
|---|---|---|
| Positive, long | -694 (62 days) | +99 (59 days) |
| Negative, short | -513 (60 days) | +8 (64 days) |

Splitting by size shows this lead is weaker than it first looked. Following the opening, after cost:

| Opening move (points) | Trades | Chance of profit | Total |
|---|---|---|---|
| 0 to under 20 | 64 | 30% | -877 |
| 20 to under 40 | 51 | 31% | -634 |
| 40 to under 60 | 41 | 49% | +624 |
| 60 to under 80 | 32 | 44% | +72 |
| 80 to under 120 | 36 | 42% | +121 |
| 120 or more | 21 | 24% | -405 |

Skipping moves under 44 points gives +162 for the year, but -381 in the first half and +543 in the second.

## Other target and stop sizes
Of 42 target/stop combinations for following the opening, 5 were profitable after cost in both halves of the year, 3 of them with a 75-point stop. With that many combinations, a few good ones are expected by luck alone, so this needs testing on more years too.

**In both cases:** this is a lead, not a rule: the samples are small and the split was examined after the fact. Test it on 3-4 years of data, along with other target and stop sizes.

## Data notes and limits
- Source: Upstox public historical data. Daily opens, highs and lows matched Yahoo, except one high: for 30 Nov 2026 Yahoo's daily figure is wrong. Its own 5-minute data agrees with the candles used here.
- The short 8 Nov 2026 session was excluded. One day had a flat opening; it is not in the tables.
- A second, separate calculation matched all 492 trades.
- This is the spot index. Futures differ slightly, and option profits will not move point for point.
- One year is a small sample, and past results do not guarantee future ones.

## Files
- [Results page](https://vrushank15.github.io/nifty-930/): `index.html`, calculated results only.
- `nifty_open_930_study.py`: the test. Target, stop, exit times and cost are settings at the top. It downloads its own data when run.
- `build_dashboard.py`: builds a fuller dashboard, with day charts, for use on your own computer.
- `build_public_page.py`: builds the results page.

Needs Python with `pandas` and `requests`. Price data, and files containing it, are deliberately not included here. Check the data provider's terms before sharing anything that contains prices.

For information and education only; not investment advice.
