# Reorder sheet for a gift shop

**Question.** For each product, how much should a real online shop order, how much safety stock should it hold, and when should it reorder?

**Answer.** `reorder_sheet.xlsx` works it out for 890 products and recalculates when you change the delivery time, service level or costs. Tested on the following year, the textbook formula needed almost the same stock as a simple "four weeks of cover" rule. A shorter delivery time helped much more.

![Stock needed for each level of service, for three reorder rules](charts/rules.png)

## Use the workbook

1. Open `reorder_sheet.xlsx` and set the five yellow cells at the top.
2. Type what you have in stock and on order. The last column shows how many to order today.
3. The other tabs show the cost of a longer delivery time, the year-two test and a short guide.

## Results

Rules were set on December 2009 to November 2010 and run day by day on the next 52 weeks, with a 4-week delivery time.

| Rule | Sales value served | Average stock at cost |
| :--- | ---: | ---: |
| Four weeks of cover for every product | 95.7% | £659,600 |
| Textbook safety stock, 95% setting | 95.5% | £643,100 |
| Enough for 95% of the 4-week periods seen in year one | 96.6% | £699,500 |

- **At the same service**, the textbook formula needs 0.4% less stock than four weeks of cover. Using the year-one record needs 4% less. Both are small.
- **Delivery time matters more.** Cutting it from 4 weeks to 2 lowers stock by 17% with the textbook formula, and service rises slightly to 96.0%.
- **Why the formula gains so little:** 64% of the products sell very unevenly, and unit sales of these products fell to 71% of the first year's level. Averages from last year were a weak guide.

## Method

1. **Clean.** Remove 22,523 lines repeated in both sheets, postage and test codes, and 6,255 sales that were later cancelled in full.
2. **Choose products.** Keep the 890 that sold in at least 40 of the first 52 weeks. They made 61% of that year's sales value.
3. **Group.** By value (A, B, C) and by how steady sales are (X, Y, Z).
4. **Order size.** The economic order quantity.
5. **Safety stock and reorder point.** Service factor × weekly spread × square root of delivery weeks, added to average sales during delivery.
6. **Test.** Simulate the next year one day at a time. Demand that cannot be met is counted as lost.

## Assumed, not in the data

| Input | Value | Tested |
| :--- | :--- | :--- |
| Delivery time | 4 weeks | 2 and 8 |
| Cost of placing an order | £20 | £5 and £50 |
| Holding cost | 20% of item cost a year | 10% and 30% |
| Item cost | 50% of selling price | Not tested |

## Checks

- Order size, safety stock and reorder point in Excel match the Python code for all 890 products, at two different settings. The workbook has no error cells.
- Tests work through the formulas, the simulation and the cancelled orders by hand.

## Limits

- The data shows sales, not demand. If a product was out of stock, the lost sale is not visible.
- Products that sell only at Christmas need a one-time order instead, and are left out.
- One shop and one test year.

## Run it

Needs Python with pandas, openpyxl, matplotlib and pytest, and the data file from the link below.

```
python src/clean.py online_retail_ii.zip
python src/run.py
python src/make_workbook.py
python -m pytest tests
```

Open and save the workbook once in Excel after rebuilding it, so that its values are stored.

**Data:** Daqing Chen, [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, CC BY 4.0.
