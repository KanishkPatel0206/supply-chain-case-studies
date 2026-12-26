# Supply Chain Case Studies — Kanishk Patel

An evidence-backed supply chain KPI benchmark applying **working-capital and asset-efficiency analysis** to two major Indian automotive OEMs using FY2024–25 standalone annual reports.

| Case Study | Sector | Method & Evidence | Key Insight |
| :--- | :--- | :--- | :--- |
| [**Maruti Suzuki vs. Hyundai India**](maruti-vs-hyundai/executive_summary.md) | Automotive OEMs (FY2024–25) | Standalone Annual Reports (INR Mn), **100% Python-reconciled KPIs** | Both run negative **C2C cycles** (**−3.58 wks** vs. **−1.97 wks**); Maruti wins on payables power & margin (`9.19%`), Hyundai wins on collections (`30.18×`), PPET (`10.91×`), and ROE (`42.16%`) |

![Maruti vs. Hyundai C2C Decomposition](assets/maruti_hyundai_c2c.png)
![Maruti vs. Hyundai Turnover Ratios](assets/maruti_hyundai_turnover.png)

## Data Integrity Note
Every figure in `maruti-vs-hyundai/` was recomputed directly in Python from the raw FY2024–25 standalone financial statements (see [`kpis_reconciled.json`](maruti-vs-hyundai/kpis_reconciled.json)), resolving earlier rounding discrepancies between narrative text and tables.

## Author
**Kanishk Patel** — B.Tech. Mechanical Engineering, IIT Tirupati &middot; BS Data Science &amp; Applications, IIT Madras (Online)
