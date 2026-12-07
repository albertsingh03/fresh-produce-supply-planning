# Fresh Produce Supply Planning

How much fresh produce should a distributor buy each week? Too little and customers go unserved. Too much and stock expires. This project tests three buying policies on invented demand for eight perishable items.

All data is generated (`src/planning.py`, fixed seed). No real company, supplier, price or volume is represented.

## The business problem

Perishable supply chains pay for mistakes in both directions. A one-week item such as herbs loses all its value if it is not sold, while a three-week item such as onions can wait. Applying one safety-stock rule to everything wastes money on short-life items and starves high-margin ones.

## Approach

- **Demand and forecast.** Weekly demand per item with seasonality and noise; forecast is a 6-week moving average, with forecast error measured over the last 12 weeks.
- **Netting.** Next week's purchase equals forecast plus safety stock, minus stock that will still be sellable next week (stock that expires at the week turn is not counted). Stock is sold oldest first.
- **Two sources.** The cheaper source has limited capacity; the rest comes from a dearer source (25% more).
- **Three policies**, same demand for each:
  1. no safety stock (z = 0);
  2. the same safety stock for every item (z = 1.65);
  3. a newsvendor rule: target service level = (price - cost) / ((price - cost) + cost of surplus), where leftover stock keeps part of its cost if the item lasts another week.
- **Measures.** Fill rate, expired share of purchases, gross margin; plus a sensitivity that charges a share of missed-sale value (customer goodwill).

## Run it

Python 3.9+, standard library only.

```
python3 run.py                                 # prints results, writes output/report.html
python3 -B -m unittest discover -s tests -q    # 9 tests
```

## What the sample run shows

| Policy | Fill | Expired | Margin |
|---|---|---|---|
| no safety stock | 93.3% | 3.0% | $572,553 |
| same safety stock for all | 97.9% | 18.0% | $402,959 |
| margin and shelf-life aware | 96.2% | 5.3% | $563,432 |

- A single high safety-stock rule buys the best fill rate but wastes 18% of purchases and loses about $170k of margin. Blanket caution is expensive for perishables.
- The margin-aware rule keeps fill near 96% with little waste. On pure gross margin it is about 1.6% behind buying no safety stock at all.
- It overtakes no safety stock once a missed sale costs about a quarter of its value in lost goodwill or regulars. That assumption decides the answer, so it is shown rather than hidden.

These figures describe invented data and show how to frame the decision. They are not benchmarks for any real operation.

## Limits

- One stage (buy and sell); no processing, transport, labour or multi-site distribution.
- The forecast is deliberately simple and lags seasonality.
- The leftover-value rule is an approximation, not a measured ageing curve.
- Prices do not respond to stock levels; no markdowns.
