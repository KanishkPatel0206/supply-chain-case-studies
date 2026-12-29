# Maruti Suzuki India Ltd. vs. Hyundai Motor India Ltd. — FY2024–25 Supply Chain KPIs

**Basis:** Standalone Financial Statements (FY2024–25 Annual Integrated Reports, year ended 31 March 2025; values in **₹ Million**, 52-week year).  
**Reconciliation:** All metrics below were recomputed directly in Python from the raw financial line items ([`kpis_reconciled.json`](kpis_reconciled.json)), resolving earlier rounding inconsistencies between narrative text and tables.

![Cash-to-Cash Cycle Decomposition](../assets/maruti_hyundai_c2c.png)
![Turnover Ratios](../assets/maruti_hyundai_turnover.png)

## 1. Raw Financial Statement Inputs (Standalone, ₹ Million)

| Particulars | Maruti Suzuki | Hyundai India |
| :--- | ---: | ---: |
| Revenue from Operations | 1,519,001.00 | 676,538.10 |
| Cost of Materials Consumed | 529,271.00 | 493,978.87 |
| Purchases of Stock-in-Trade | 564,340.00 | 7,497.41 |
| Changes in Inventories (Finished Goods / Work-in-Progress / Stock-in-Trade) | 8,903.00 | 1,772.37 |
| Cost of Materials Consumed for Own Use | 3,169.00 | 409.77 |
| Trade Receivables (net) | 65,377.00 | 22,413.98 |
| Inventories | 51,230.00 | 34,043.57 |
| Trade Payables (Total) | 174,211.00 | 69,726.20 |
| Property, Plant & Equipment (carrying amount) | 236,382.00 | 62,002.36 |
| Net Profit for the year (Net Income) | 139,552.00 | 54,922.47 |
| Financial Costs (Interest Expense) | 1,931.00 | 1,271.45 |
| Profit Before Tax | 191,832.00 | 73,910.55 |
| Total Tax Expense | 52,280.00 | 18,988.08 |
| Total Equity — March 31, 2025 | 940,467.00 | 157,667.80 |
| Total Equity — March 31, 2024 | 839,820.00 | 102,848.74 |
| Total Assets — March 31, 2025 | 1,256,202.00 | 293,715.22 |
| Total Assets — March 31, 2024 | 1,102,848.00 | 256,537.46 |

## 2. Reconciled Working-Capital & Supply Chain KPIs

| Metric | Formula | Maruti Suzuki | Hyundai India | Stronger |
| :--- | :--- | ---: | ---: | :--- |
| **Cost of Goods Sold (COGS)** (₹ Mn) | Cost of Materials Consumed + Purchases of Stock-in-Trade + Changes in Inventories − Cost of Materials Consumed for Own Use | 1,099,345.00 | 502,838.88 | — |
| **Accounts Payable Turnover (APT)** | Cost of Goods Sold / Trade Payables | 6.31× | **7.21×** | — *(Maruti holds cash longer)* |
| **Accounts Receivable Turnover (ART)** | Revenue from Operations / Trade Receivables | 23.23× | **30.18×** | Hyundai |
| **Inventory Turnover (INVT)** | Cost of Goods Sold / Inventories | **21.46×** | 14.77× | Maruti |
| **Property, Plant & Equipment Turnover (PPET)** | Revenue from Operations / Property, Plant & Equipment | 6.43× | **10.91×** | Hyundai |
| **Weeks Payable** | 52 / Accounts Payable Turnover | **8.24 weeks** | 7.21 weeks | Maruti *(supplier power)* |
| **Weeks in Inventory** | 52 / Inventory Turnover | **2.42 weeks** | 3.52 weeks | Maruti |
| **Weeks in Receivables** | 52 / Accounts Receivable Turnover | 2.24 weeks | **1.72 weeks** | Hyundai |
| **Cash-to-Cash (C2C) Cycle** | Weeks in Inventory + Weeks in Receivables − Weeks Payable | **−3.58 weeks** | −1.97 weeks | Maruti |

## 3. Profitability, Efficiency & Leverage

| Metric | Formula | Maruti Suzuki | Hyundai India | Stronger |
| :--- | :--- | ---: | ---: | :--- |
| **Net Profit Margin** | Net Income / Revenue from Operations | **9.19%** | 8.12% | Maruti |
| **Total Asset Turnover** | Revenue from Operations / Average Total Assets | 1.29× | **2.46×** | Hyundai |
| **Equity Multiplier (Leverage)** | Average Total Assets / Average Shareholder Equity | 1.33× | 2.11× | Maruti *(lower risk)* |
| **Return on Assets (ROA)** *(after-tax interest adjusted)* | (Net Income + Interest Expense × (1 − Effective Tax Rate)) / Average Total Assets | 11.95% | **20.31%** | Hyundai |
| **Return on Equity (ROE)** | Net Income / Average Shareholder Equity | 15.68% | **42.16%** | Hyundai |
| **Effective Tax Rate** | Total Tax Expense / Profit Before Tax | 27.25% | 25.69% | — |

## 4. Key Findings
1. **Both companies run negative Cash-to-Cash cycles** — collecting from customers and turning inventory *before* paying suppliers (`Maruti: −3.58 weeks` vs. `Hyundai: −1.97 weeks`).
2. **Maruti's Cash-to-Cash edge is driven by scale and inventory velocity:** It turns inventory faster (`21.46×` vs. `14.77×`) and takes **1.03 weeks longer** to pay suppliers (`8.24 weeks` vs. `7.21 weeks`), reflecting strong supplier bargaining power.
3. **Hyundai wins on collections and asset utilization:** Faster receivables collection (`30.18×`, `1.72 weeks` vs. `2.24 weeks`) and markedly higher **Property, Plant & Equipment Turnover** (`10.91×` vs. `6.43×`), generating substantially more revenue per rupee of fixed assets.
4. **Return vs. risk trade-off:** Hyundai delivers higher **Return on Equity (`42.16%` vs. `15.68%`)** and **Return on Assets (`20.31%` vs. `11.95%`)**, driven by nearly double the Total Asset Turnover and higher financial leverage (`2.11×` vs. `1.33×`), whereas Maruti maintains a safer balance sheet and higher Net Profit Margin (`9.19%` vs. `8.12%`).

## Sources
- Maruti Suzuki India Limited — Standalone Annual Report FY2024–25: [MSIL_IR_2024_25_HR.pdf](https://www.marutisuzuki.com/pdf-viewer?pdf=%2Fcontent%2Fdam%2Farena-eds%2Fcorporate%2Fpdf%2Fcompany-reports%2F2024-2025%2FMSIL_IR_2024_25_HR.pdf)
- Hyundai Motor India Limited — Standalone Annual Report FY2024–25: [annual-report2024-25.pdf](https://www.hyundai.com/content/dam/hyundai/in/en/images/investor-relations/annualreports/annual-report2024-25.pdf)
