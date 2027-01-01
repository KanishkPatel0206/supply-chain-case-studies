# Maruti's regional stockyards

**Question.** Where should Maruti Suzuki keep regional stockyards, how many are worth having, and does a new plant at Kharkhoda or in Gujarat make delivery cheaper?

**Answer.** The first few yards bring most of the savings. In the model, going from 1 yard to 10 cuts the yearly delivery cost from ₹10,809 crore to ₹4,718 crore, while going from 17 to 25 saves only ₹145 crore more. With 17 yards, a new plant in Gujarat is ₹329 crore a year cheaper to deliver from than one at Kharkhoda.

![Map of 17 stockyards, and delivery cost by number of yards](charts/yards.png)

**Try it:** open `index.html` in a browser. Choose 1 to 25 yards, add a new plant, and point at a yard to see the towns it serves.

## Results

| Stockyards | Delivery cost a year | Average last leg |
| ---: | ---: | ---: |
| 1 | ₹10,809 crore | 1,059 km |
| 5 | ₹5,277 crore | 401 km |
| 10 | ₹4,718 crore | 241 km |
| 17 | ₹4,413 crore | 147 km |
| 25 | ₹4,268 crore | 110 km |

**Kharkhoda or Gujarat, 250,000 more cars a year, 17 yards**

| Share of new cars exported | Extra cost, Kharkhoda | Extra cost, Gujarat |
| ---: | ---: | ---: |
| 0% | ₹754 crore | ₹426 crore |
| 50% | ₹700 crore | ₹281 crore |
| 100% | ₹653 crore | ₹170 crore |

- Gujarat stays cheaper in all 15 cases tested with 17 yards, by ₹305 to ₹512 crore a year. The cases change the export share and the bulk transport rate.
- Kharkhoda is cheaper only with one yard, or with two yards when at least 75% of the new cars are exported.
- News reports put the plants at ₹7,410 crore for Kharkhoda and ₹10,189 crore for Gujarat, which includes shared infrastructure. This model does not weigh that gap.

## Method

1. **Demand.** Maruti's 1,795,259 home sales in FY2024-25 are shared out by each state's car registrations, then over the eight largest towns in each state by population. That gives 251 towns.
2. **Supply.** Haryana, Gujarat and the cars bought from Toyota, at their FY2024-25 levels. Exports go to Mundra port.
3. **Yards.** A mixed-integer model picks the best yards from 73 towns, and which plant fills each. Every answer is within 0.02% of the best possible.
4. **Cost.** Scaled so that 17 yards cost ₹4,413 crore, Maruti's real delivery bill. Maruti says its Manesar rail siding serves 17 hubs.

## Assumed

| Input | Value | Tested |
| :--- | :--- | :--- |
| Road distance | 1.3 times the straight line | No; the scaling to the real bill cancels it out |
| Bulk rate to a yard, against the last leg | 60% | 40% and 80% |
| Real number of yards | 17 | No |

A cheaper bulk rate makes yards more useful: going from 17 to 25 saves ₹257 crore at 40%, and ₹84 crore at 80%.

## Checks

- With one yard, the model gives the same answer as trying a third of the places one by one, plus its own choice.
- With six yards, 25 random swaps of a yard never found a cheaper answer.
- Every car is counted from plant to yard or port.

## Limits

- **Same market share everywhere.** The model assumes Maruti sells the same share of cars in every state. This is the weakest point.
- These are the model's places, not Maruti's real yards.
- Yard rent and staff are not published, so the model shows the savings but not the best number of yards.
- Any plant can make any model, and exports all leave from Mundra.
- The delivery bill may include other costs, such as spare parts.
- The Gujarat site is placed near Sanand; its exact position was not checked.

## Run it

Needs Python with numpy, scipy, matplotlib and pytest.

```
python -m pytest tests
python src/run.py
python src/build_page.py
```

**Data:** Maruti Suzuki press releases and Annual Integrated Report 2024-25; state registrations from the [VAHAN dashboard](https://vahan.parivahan.gov.in/vahan4dashboard/), read on 26 December 2026; towns from [GeoNames](https://www.geonames.org/), CC BY 4.0.

An independent student project, not connected with Maruti Suzuki.
