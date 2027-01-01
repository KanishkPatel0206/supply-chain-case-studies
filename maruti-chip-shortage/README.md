# Maruti's chip shortage, 2021 to 2023

**Question.** How many cars did the chip shortage cost Maruti Suzuki, and how much spare stock would have prevented it?

**Answer.** An estimated 468,000 cars over 23 months. Three weeks of spare chips would have covered the two worst months, August and September 2021. Covering the whole shortage would have taken about 12 weeks.

![Cars built, saved by four weeks of spare chips, and still lost each month](charts/shortage.png)

**Try it:** open `index.html` in a browser. Move the spare-chip slider to see lost cars come back month by month. A second slider adds another supplier, and a third shows how long catching up takes.

## Results

| Defence | Cars saved | Cars lost | First losses |
| :--- | ---: | ---: | :--- |
| None | 0 | 468,000 | August 2021 |
| 2 weeks of spare chips | 77,200 | 390,800 | September 2021 |
| 4 weeks of spare chips | 154,400 | 313,600 | October 2021 |
| 8 weeks of spare chips | 308,700 | 159,300 | June 2022 |
| Second supplier for 30% | 140,400 | 327,600 | August 2021 |
| 4 weeks, and a second supplier for 30% | 294,800 | 173,200 | January 2022 |

- Output fell from 170,719 cars in July 2021 to 81,278 in September 2021.
- July 2023 is the first month whose production notice does not mention the shortage.
- Building 5% more than normal from then on, the missing cars would take 58 months to build. With 4 weeks of spare chips it would take 39. Both assume that every customer waits.

## Method

1. **Losses.** Maruti gave estimates of cars not built: 270,000 in FY2021-22, about 170,000 in FY2022-23 and over 28,000 in April to June 2023. Quarterly figures are in `data/published_losses.csv` with their sources.
2. **Months.** Each quarter's loss is shared over its months by assuming the factory aimed for the same output every month.
3. **Spare chips.** One week of spare chips is enough for 38,591 cars, the pace of June and July 2021. Chips are used as soon as they are needed.
4. **Second supplier.** It covers a fixed share of the missing chips and is not hit by the shortage.

**Check against another method.** Taking June and July 2021 as normal gives 223,130 lost cars up to March 2022. Maruti's estimate is 270,000, so the two agree on the scale but not the exact number.

## Limits

- Maruti does not publish its chip stock, chips per car or chip costs. Results are in weeks and cars, not rupees, so they do not say which defence is cheapest.
- Spare stock helps only if it holds the kinds of chip that run short.
- A supplier that is not hit is a generous assumption in a worldwide shortage.
- The monthly split is our estimate. Holiday and maintenance months, such as December and June, can look worse than they were.
- Three of the eight quarterly figures come from news reports, one from the chairman as quoted in the news, and one is worked out from the yearly total.

## Run it

Needs Python with matplotlib and pytest.

```
python -m pytest tests
python src/run.py
```

An independent student project, not connected with Maruti Suzuki.
