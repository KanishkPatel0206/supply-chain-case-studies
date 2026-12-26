# Maruti Suzuki India Ltd. vs. Hyundai Motor India Ltd. — FY2024–25 Supply Chain KPIs

**Basis:** Standalone Financial Statements (FY2024–25 Annual Integrated Reports, year ended 31 March 2025; values in **₹ Million**, 52-week year).  
**Reconciliation:** All metrics below were recomputed directly in Python from the raw financial line items ([`kpis_reconciled.json`](kpis_reconciled.json)), resolving earlier rounding inconsistencies between narrative text and tables.

![C2C Cycle Decomposition](../assets/maruti_hyundai_c2c.png)
![Turnover Ratios](../assets/maruti_hyundai_turnover.png)

## 1. Reconciled Working-Capital & Supply Chain KPIs
| Metric | Formula | Maruti Suzuki | Hyundai India | Stronger |
| :--- | :--- | ---: | ---: | :--- |
| **COGS** (₹ Mn) | Materials + Stock-in-Trade + ΔInv − Own Use | 1,099,345.00 | 502,838.88 | — |
| **APT** — Payables Turnover | COGS / Trade Payables | 6.31× | **7.21×** | — *(Maruti holds cash longer)* |
| **ART** — Receivables Turnover | Revenue / Trade Receivables | 23.23× | **30.18×** | Hyundai |
| **INVT** — Inventory Turnover | COGS / Inventories | **21.46×** | 14.77× | Maruti |
| **PPET** — Fixed Asset Turnover | Revenue / PP&E | 6.43× | **10.91×** | Hyundai |
| **Weeks Payable** | 52 / APT | **8.24 wks** | 7.21 wks | Maruti *(supplier power)* |
| **Weeks Inventory** | 52 / INVT | **2.42 wks** | 3.52 wks | Maruti |
| **Weeks Receivable** | 52 / ART | 2.24 wks | **1.72 wks** | Hyundai |
| **C2C Cycle** | Wk Inv + Wk Rec − Wk Pay | **−3.58 wks** | −1.97 wks | Maruti |

## 2. Profitability, Efficiency & Leverage
| Metric | Maruti Suzuki | Hyundai India | Stronger |
| :--- | ---: | ---: | :--- |
| **Net Profit Margin** | **9.19%** | 8.12% | Maruti |
| **Total Asset Turnover** | 1.29× | **2.46×** | Hyundai |
| **Equity Multiplier (Leverage)** | 1.33× | 2.11× | Maruti *(lower risk)* |
| **ROA** *(after-tax interest adj.)* | 11.95% | **20.31%** | Hyundai |
| **ROE** | 15.68% | **42.16%** | Hyundai |
| **Effective Tax Rate** | 27.25% | 25.69% | — |

## 3. Key Findings
1. **Both OEMs run negative Cash-to-Cash (C2C) cycles** — collecting from customers and turning inventory *before* paying suppliers (`Maruti: −3.58 wks` vs. `Hyundai: −1.97 wks`).
2. **Maruti's C2C edge is driven by scale and inventory velocity:** It turns inventory faster (`21.46×` vs. `14.77×`) and takes **1.03 weeks longer** to pay suppliers (`8.24` vs. `7.21 wks`), reflecting strong supplier bargaining power.
3. **Hyundai wins on collections and asset utilization:** Faster receivables collection (`30.18×`, `1.72 wks` vs. `2.24 wks`) and markedly higher **PP&E turnover** (`10.91×` vs. `6.43×`), generating substantially more revenue per rupee of fixed assets.
4. **Return vs. risk trade-off:** Hyundai delivers higher **ROE (`42.16%` vs. `15.68%`)** and **ROA (`20.31%` vs. `11.95%`)**, driven by nearly double the total asset turnover and higher financial leverage (`2.11×` vs. `1.33×`), whereas Maruti maintains a safer balance sheet and higher net profit margin (`9.19%` vs. `8.12%`).

## Sources
- Maruti Suzuki India Limited — Standalone Annual Report FY2024–25 (`MSIL_IR_2024_25_HR.pdf`)
- Hyundai Motor India Limited — Standalone Annual Report FY2024–25 (`annual-report2024-25.pdf`)
