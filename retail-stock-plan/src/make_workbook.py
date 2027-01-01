"""Build reorder_sheet.xlsx with live formulas: python src/make_workbook.py (after run.py)"""
import json
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart.axis import ChartLines
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.drawing.line import LineProperties
from openpyxl.chart import LineChart, Reference, ScatterChart, Series
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
import stock as s

p = pd.read_csv(s.ROOT / "results/products.csv", dtype={"code": str}).sort_values("value", ascending=False)
R = json.load(open(s.ROOT / "results/results.json", encoding="utf8"))
F = lambda **k: Font(name="Arial", size=k.pop("size", 10), **k)
INPUT, HEAD = PatternFill("solid", fgColor="FFF2A0"), PatternFill("solid", fgColor="24404F")
SOFT = PatternFill("solid", fgColor="E8EEF1"); thin = Side(style="thin", color="C5D0D6")
wb = Workbook(); ws = wb.active; ws.title = "Reorder sheet"


def put(w, ref, v, font=None, fmt=None, fill=None, wrap=False):
    c = w[ref]; c.value = v; c.font = font or F()
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    c.alignment = Alignment(wrap_text=wrap, vertical="top" if wrap else "center")
    return c


def heads(w, row, names):
    for i, n in enumerate(names, 1):
        c = w.cell(row, i, n); c.font = F(bold=True, color="FFFFFF"); c.fill = HEAD
        c.alignment = Alignment(wrap_text=True, vertical="center", horizontal="left" if i < 3 else "center")


put(ws, "A1", "Reorder sheet", F(size=16, bold=True))
put(ws, "A2", "Change a yellow cell and every product recalculates. Type your stock in columns L and M to see what to order today.", F(color="555555"))
inputs = [("Delivery time, weeks", 4, "0.0", "Assumed. Try 2 to 8."), ("Service level", .95, "0.0%", "Assumed. Chance of not running out before a delivery arrives."),
          ("Cost of placing one order, £", 20, "0.00", "Assumed. Try 5 to 50."), ("Holding cost, share of item cost a year", .2, "0%", "Assumed. Try 10% to 30%."),
          ("Item cost, share of selling price", .5, "0%", "Assumed. The shop's buying prices are not in the data.")]
for i, (n, v, f, note) in enumerate(inputs, 4):
    put(ws, f"A{i}", n, F(bold=True)); put(ws, f"D{i}", v, F(color="0000FF", bold=True), f, INPUT); put(ws, f"E{i}", note, F(color="555555"))
N0 = 12; N1 = N0 + len(p) - 1; rng = lambda c: f"{c}{N0}:{c}{N1}"
for i, (n, f, fmt) in enumerate([("Average stock, at cost", f"=SUMPRODUCT({rng('G')},{rng('H')}/2+{rng('I')})", "£#,##0"),
                                 ("of which safety stock", f"=SUMPRODUCT({rng('G')},{rng('I')})", "£#,##0"),
                                 ("Orders a year", f"=SUMPRODUCT({rng('E')}*52/{rng('H')})", "#,##0"),
                                 ("Products to order today", f'=COUNTIF({rng("N")},">0")', "#,##0")], 4):
    put(ws, f"K{i}", n, F(bold=True)); put(ws, f"N{i}", f, F(bold=True), fmt, SOFT)
heads(ws, N0 - 1, ["Code", "Product", "Value group", "Steadiness group", "Average weekly sales", "Weekly spread", "Item cost, £", "Order size", "Safety stock",
                   "Reorder point", "Selling price, £", "In stock now", "On order now", "Order today"])
ws.row_dimensions[N0 - 1].height = 44
for r, q in enumerate(p.itertuples(), N0):
    row = [q.code, q.name, q.abc, f'=IF(F{r}/E{r}<=0.5,"X",IF(F{r}/E{r}<=1,"Y","Z"))', q.mean, q.sd, f"=K{r}*$D$8",
           f"=MAX(1,ROUND(SQRT(2*E{r}*52*$D$6/($D$7*G{r})),0))", f"=ROUNDUP(ROUND(NORMSINV($D$5)*F{r}*SQRT($D$4),6),0)",
           f"=ROUNDUP(ROUND(E{r}*$D$4+I{r},6),0)", q.price, None, None,
           f'=IF(L{r}="","",IF(L{r}+M{r}<=J{r},H{r}*(INT((J{r}-L{r}-M{r})/H{r})+1),0))']
    for i, v in enumerate(row, 1):
        c = ws.cell(r, i, v); c.font = F(color="0000FF" if i in (5, 6, 11, 12, 13) else "000000", bold=i in (8, 9, 10, 14))
        c.number_format = {5: "#,##0.0", 6: "#,##0.0", 7: "0.00", 11: "0.00"}.get(i, "#,##0" if i > 7 else "General")
        if i in (3, 4): c.alignment = Alignment(horizontal="center")
        if i in (12, 13): c.fill = INPUT
        c.border = Border(bottom=thin)
for c, w in zip("ABCDEFGHIJKLMN", (10, 38, 9, 11, 11, 10, 10, 10, 10, 10, 10, 10, 10, 11)):
    ws.column_dimensions[c].width = w
ws.freeze_panes = f"C{N0}"; ws.auto_filter.ref = f"A{N0 - 1}:N{N1}"; ws.sheet_view.showGridLines = False
ws.conditional_formatting.add(rng("N"), FormulaRule(formula=[f'AND(ISNUMBER(N{N0}),N{N0}>0)'], fill=PatternFill("solid", bgColor="F8C9A0"), font=Font(bold=True)))
for ref, lo, hi, msg in (("D4", .5, 26, "0.5 to 26 weeks"), ("D5", .5, .9999, "50% to 99.99%"), ("D6", .01, 10000, "more than 0"), ("D7", .01, 1, "1% to 100%"), ("D8", .01, 1, "1% to 100%")):
    v = DataValidation(type="decimal", operator="between", formula1=str(lo), formula2=str(hi), showErrorMessage=True, errorTitle="Check this value", error=f"Enter {msg}."); ws.add_data_validation(v); v.add(ref)
v = DataValidation(type="decimal", operator="greaterThanOrEqual", formula1="0", allow_blank=True, showErrorMessage=True, errorTitle="Check this value", error="Enter 0 or more."); ws.add_data_validation(v); v.add(f"L{N0}:M{N1}")

# delivery time
w = wb.create_sheet("Delivery time"); w.sheet_view.showGridLines = False
put(w, "A1", "What a longer delivery time costs", F(size=16, bold=True))
put(w, "A2", "Uses the service level and costs on the Reorder sheet. Order sizes do not depend on delivery time.", F(color="555555"))
heads(w, 4, ["Delivery time, weeks", "Safety stock, at cost", "Order stock, at cost", "Average stock, at cost"]); w.row_dimensions[4].height = 32
S = "'Reorder sheet'!"
for i, L in enumerate(range(1, 13), 5):
    put(w, f"A{i}", L, F(color="0000FF")); put(w, f"B{i}", f"=NORMSINV({S}$D$5)*SQRT(A{i})*SUMPRODUCT({S}{rng('F')},{S}{rng('G')})", F(color="008000"), "£#,##0")
    put(w, f"C{i}", f"=SUMPRODUCT({S}{rng('G')},{S}{rng('H')})/2", F(color="008000"), "£#,##0"); put(w, f"D{i}", f"=B{i}+C{i}", F(bold=True), "£#,##0")
put(w, "A18", "Safety stock here is not rounded up per product, so it is slightly below the Reorder sheet total.", F(color="555555"))
for c in "ABCD": w.column_dimensions[c].width = 21
ch = LineChart(); ch.title = "Average stock by delivery time"; ch.height, ch.width = 9, 17
ch.add_data(Reference(w, min_col=2, max_col=4, min_row=4, max_row=16), titles_from_data=True); ch.set_categories(Reference(w, min_col=1, min_row=5, max_row=16))
for q, c in zip(ch.series, ("D9822B", "8FA3AE", "24404F")): q.graphicalProperties.line.solidFill = c; q.graphicalProperties.line.width = 28000; q.smooth = False
ch.x_axis.title, ch.y_axis.title = "Delivery time, weeks", "Stock at cost, £"; ch.y_axis.number_format = "#,##0"; ch.legend.position = "b"
w.add_chart(ch, "F4")

# year-two test
t = wb.create_sheet("Year-two test"); t.sheet_view.showGridLines = False
put(t, "A1", "Would these rules have worked?", F(size=16, bold=True))
put(t, "A2", "Rules were set from December 2009 to November 2010, then run day by day on the next 52 weeks. These are saved results from src/run.py and do not change with the yellow cells.", F(color="555555"))
heads(t, 4, ["Rule", "Setting", "Share of sales value served", "Average stock, at cost", "Days short per product", "Orders placed"]); t.row_dimensions[4].height = 32
i = 5; groups = []
for k, curve in R["rules"].items():
    a = i
    for x, v in curve.items():
        lab = f"{x} weeks" if k.startswith("Same") else f"{float(x):.1%}"
        for c, val, fmt in zip("ABCDEF", (k, lab, v["sales value served"], v["stock at cost"], v["days short per product"], v["orders"]), (None, None, "0.0%", "£#,##0", "0.0", "#,##0")):
            put(t, f"{c}{i}", val, F(), fmt)
        i += 1
    groups.append((k, a, i - 1))
for c, wd in zip("ABCDEF", (24, 12, 16, 16, 14, 12)): t.column_dimensions[c].width = wd
sc = ScatterChart(); sc.style = 13; sc.title = "Stock needed for each level of service"; sc.height, sc.width = 10, 18
for (k, a, b), c in zip(groups, ("8FA3AE", "D9822B", "24404F")):
    q = Series(Reference(t, min_col=4, min_row=a, max_row=b), Reference(t, min_col=3, min_row=a, max_row=b), title=k)
    q.graphicalProperties.line.solidFill = c; q.graphicalProperties.line.width = 26000; q.smooth = False; q.marker.symbol = "circle"; q.marker.size = 6
    q.marker.graphicalProperties.solidFill = c; q.marker.graphicalProperties.line.solidFill = c; sc.series.append(q)
sc.x_axis.title, sc.y_axis.title = "Share of sales value served", "Average stock at cost, £"; sc.x_axis.number_format = "0%"; sc.y_axis.number_format = "#,##0"
sc.x_axis.scaling.min, sc.x_axis.scaling.max, sc.y_axis.scaling.min = .86, 1.0, 300000; sc.legend.position = "b"
t.add_chart(sc, "H4")
for c in (ch, sc):
    c.roundedCorners = False; c.legend.overlay = False; c.title.overlay = False
    for ax in (c.x_axis, c.y_axis): ax.delete = False; ax.title.overlay = False
    c.y_axis.majorGridlines = ChartLines(spPr=GraphicalProperties(ln=LineProperties(solidFill="DDE4E8")))
sc.x_axis.majorGridlines = None

# guide
g = wb.create_sheet("Guide"); g.sheet_view.showGridLines = False; g.column_dimensions["A"].width = 26; g.column_dimensions["B"].width = 92
put(g, "A1", "How to use this workbook", F(size=16, bold=True))
lines = [("Yellow cells", "The only cells to change: the five settings, and your stock in columns L and M of the Reorder sheet."),
         ("Order size", "Square root of (2 × yearly units × cost of an order ÷ yearly holding cost of one item). It balances ordering cost against holding cost."),
         ("Safety stock", "Service factor × weekly spread × square root of delivery weeks. Extra stock for weeks that sell more than average."),
         ("Reorder point", "Average sales over the delivery time, plus safety stock. Order when stock in hand plus stock on order is at or below this."),
         ("Value group", "A: products that made the first 80% of sales value in the first year. B: up to 95%. C: the rest. Fixed from the data."),
         ("Steadiness group", "Weekly spread ÷ average weekly sales. X: up to 0.5. Y: up to 1. Z: above 1, so the formulas are least reliable."),
         ("Example", "The table below shows a filled-in row for the first product. It uses the live settings."),
         ("Products", f"{len(p)} products that sold in at least 40 of 52 weeks. Products that sell only at Christmas need a one-time order instead, and are left out."),
         ("Totals", f"The Reorder sheet total expects sales to stay at the first year's level. In the test, unit sales of these products fell to {R['year two units / year one']:.0%} of that, so real stock ran higher."),
         ("Limits", "The data shows sales, not demand: if a product was out of stock, the lost sale is not visible. Delivery time and costs are assumptions."),
         ("Data", "Online Retail II, a UK gift seller, December 2009 to December 2011. Daqing Chen, UCI Machine Learning Repository, CC BY 4.0. https://archive.ics.uci.edu/dataset/502/online+retail+ii")]
for i, (a, b) in enumerate(lines, 3):
    put(g, f"A{i}", a, F(bold=True), wrap=True); put(g, f"B{i}", b, wrap=True); g.row_dimensions[i].height = 28
put(g, "A16", "Example row", F(bold=True))
for i, (a, b, f) in enumerate([("Product", f"={S}B{N0}", None), ("In stock now", 900, "#,##0"), ("On order now", 0, "#,##0"), ("Reorder point", f"={S}J{N0}", "#,##0"),
                               ("Order size", f"={S}H{N0}", "#,##0"), ("Order today", "=IF(B18+B19<=B20,B21*(INT((B20-B18-B19)/B21)+1),0)", "#,##0")], 17):
    put(g, f"A{i}", a); c = put(g, f"B{i}", b, F(color="0000FF" if isinstance(b, int) else "008000" if S in b else "000000", bold=a == "Order today"), f); c.alignment = Alignment(horizontal="left")
for q in wb: q.page_setup.orientation = "landscape"; q.page_setup.fitToWidth = 1; q.page_setup.fitToHeight = 0; q.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_title_rows = f"{N0 - 1}:{N0 - 1}"
wb.save(s.ROOT / "reorder_sheet.xlsx"); print("saved", len(p), "products")
