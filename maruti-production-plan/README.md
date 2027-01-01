# Maruti production plan, FY2024-25

**Question.** In March 2024, how should Maruti Suzuki have planned a year of car production without knowing what would sell?

**Answer.** Make the cheapest plan, then redo it every month. In this model, a plan made once in March costs ₹238 crore more than the lowest possible cost. Redoing it monthly, with the same simple forecast, cuts that to ₹120 crore.

![Extra cost of five plans, and stock with and without monthly updates](charts/plans.png)

**Try it:** open `index.html` in a browser. Pick a plan, move the cost sliders and watch the stockyard change.

## Results

| Plan | Extra cost over the lowest possible | Lowest stock in the year |
| :--- | ---: | ---: |
| Cheapest mix, redone monthly | ₹120 crore | 6,400 cars owed |
| Steady output | ₹228 crore | 82,500 cars owed |
| Cheapest mix, planned once | ₹238 crore | 82,500 cars owed |
| Maruti's real output | ₹497 crore | 15,200 cars |
| Follow demand | ₹542 crore | 83,600 cars owed |

- The lowest possible cost, with sales known in advance, is ₹6,763 crore. Nearly all of that is normal pay. The gaps between plans are a small share of it.
- Steady output and the cheapest mix are almost equal. Do not read a winner into that gap.
- Monthly updates beat the same plan made once with all six forecasts, though with Holt-Winters the gain is tiny and steady output is cheaper still. They lose when crew changes cost 3 months of pay, or when the safety stock is doubled.
- "Maruti's real output" uses the real monthly production with our assumed costs. It is not Maruti's real cost, and it does not show a mistake: real plants also plan around holidays, parts and new models.

## Method

1. **Data.** Monthly sales (April 2018 to November 2026) and production (October 2020 to November 2026) come from Maruti's press releases and filings.
2. **Forecast.** Six methods were compared using only earlier sales. "Same month last year" was the most accurate for FY2023-24 (7.7% average error), so it was chosen. In FY2024-25 it missed by 6.1%, and Holt-Winters did better at 4.7%. No method won all three years tested.
3. **Plan.** A linear program chooses crew, overtime, hiring, layoffs, stock and late cars for 12 months at the lowest cost.
4. **Test.** Each plan is then run against the sales that really happened.

## Published and assumed numbers

| Input | Value | Kind |
| :--- | :--- | :--- |
| Opening stock | 23,006 cars, worth ₹1,337 crore | Published |
| Employee cost, FY2023-24 | ₹6,302 crore, all staff | Published |
| Normal pay per car | ₹31,753 | Worked out; too high for factory labour alone, as it includes office staff |
| Yearly capacity | 26 lakh cars | Company statement; tested 24 to 28 |
| Holding a car | 10% of its value a year | Assumed; tested 6 to 15% |
| A late car | 2% of its value a month | Assumed; tested 1 to 5% |
| Overtime pay | 2 times normal | Assumed; tested 1.5 to 2.5 |
| Overtime limit | 20% of normal output | Assumed; tested 10 to 30% |
| Hiring or laying off | 1 month of pay | Assumed; tested 0.5 to 3 |
| Safety stock | 23,006 cars, the opening stock | Assumed; tested 0 to 46,012 |

June output is set lower because Maruti normally does yearly maintenance then. Sources are in `data/costs_and_capacity.csv`.

## Checks

- The planner matches five answers from standard teaching examples.
- With Maruti's real output, the model ends the year with 35,784 cars in stock. The published figure is 35,810.
- Tests confirm that the forecasts and the monthly plan never use later sales.
- The page has its own solver. It matched the Python totals in 90 comparisons across 15 settings.

## Limits

- Sales here are cars sent to dealers, not cars bought by drivers.
- Cars bought from other makers are spread evenly over the year, because only yearly figures are published.
- It treats all models as one kind of car, and it covers one year. Another year could rank the plans differently.

## Run it

Needs Python with numpy, scipy, matplotlib and pytest.

```
python -m pytest tests
python src/run.py
python src/build_page.py
python src/make_chart.py
```

An independent student project, not connected with Maruti Suzuki.
