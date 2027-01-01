# Supply Chain Case Studies — Kanishk Patel

An evidence-backed supply chain KPI benchmark applying **working-capital and asset-efficiency analysis** to two major Indian automotive OEMs using FY2024–25 standalone annual reports.

| Case Study | Sector | Method & Evidence | Key Insight |
| :--- | :--- | :--- | :--- |
| [**Maruti Suzuki vs. Hyundai India**](maruti-vs-hyundai/executive_summary.md) | Automotive OEMs (FY2024–25) | Standalone Annual Reports (INR Mn), **100% Python-reconciled KPIs** | Both run negative **C2C cycles** (**−3.58 wks** vs. **−1.97 wks**); Maruti wins on payables power & margin (`9.19%`), Hyundai wins on collections (`30.18×`), PPET (`10.91×`), and ROE (`42.16%`) |
| [**Maruti production plan**](maruti-production-plan/README.md) | Automotive production planning (FY2024–25) | Six forecasts, a cost-based 12-month plan and an **interactive planner page**; Maruti's published monthly data | In the model, redoing the plan each month cuts its extra cost over the lowest possible from **₹238 crore** to **₹120 crore** |
| [**Maruti chip shortage**](maruti-chip-shortage/README.md) | Automotive supply risk (August 2021 to June 2023) | Maruti's published loss estimates and an **interactive simulator page** with a spare-chip slider | **468,000 cars** not built; about **3 weeks** of spare chips would have covered the two worst months, and about **12 weeks** the whole shortage |
| [**Gift shop reorder sheet**](retail-stock-plan/README.md) | Online retail (UK, 2009 to 2011) | An **Excel workbook** with live formulas for 890 products, tested day by day on the following year | At the same service, the textbook formula needs only **0.4%** less stock than four weeks of cover; cutting delivery time from 4 weeks to 2 lowers stock by **17%** |
| [**Maruti stockyards**](maruti-stockyards/README.md) | Automotive distribution (FY2024–25) | Exact location model with 1 to 25 yards and an **interactive map page** | In the model, a new plant in Gujarat costs **₹329 crore** a year less to deliver from than one at Kharkhoda, with 17 yards and no extra exports |

![Maruti vs. Hyundai C2C Decomposition](assets/maruti_hyundai_c2c.png)
![Maruti vs. Hyundai Turnover Ratios](assets/maruti_hyundai_turnover.png)

## Data Integrity Note
Every figure in `maruti-vs-hyundai/` was recomputed directly in Python from the raw FY2024–25 standalone financial statements (see [`kpis_reconciled.json`](maruti-vs-hyundai/kpis_reconciled.json)), resolving earlier rounding discrepancies between narrative text and tables.

## Author
**Kanishk Patel** — B.Tech. Mechanical Engineering, IIT Tirupati &middot; BS Data Science &amp; Applications, IIT Madras (Online)
