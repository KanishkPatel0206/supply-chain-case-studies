"""Turn the raw invoice file into daily sales per product: python src/clean.py <online_retail_ii.zip>"""
import io
import sys
import zipfile
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def drop_cancelled(sales, cancels):
    """Remove each sale that the same customer later cancelled in full, latest one first."""
    open_, gone = {}, []
    ev = pd.concat([sales.assign(kind=0), cancels.assign(kind=1)]).sort_values(["date", "kind"], kind="stable")
    for i, cust, code, q, kind in zip(ev.index, ev.customer, ev.code, ev.quantity, ev.kind):
        if pd.isna(cust):
            continue
        k = (cust, code, abs(q))
        if kind == 0:
            open_.setdefault(k, []).append(i)
        elif open_.get(k):
            gone.append(open_[k].pop())
    return sales.drop(index=gone), len(gone)


def main(path):
    book = pd.read_excel(io.BytesIO(zipfile.ZipFile(path).read("online_retail_II.xlsx")), sheet_name=None)
    x = pd.concat([v.assign(sheet=k) for k, v in book.items()], ignore_index=True)
    x.columns = ["invoice", "code", "name", "quantity", "date", "price", "customer", "country", "sheet"]
    log = {"raw lines": len(x)}
    x = x[~(x.sheet.str.contains("2009") & (x.date >= "2010-12-01"))]           # the two sheets overlap for nine days
    log["after removing the overlap"] = len(x)
    x["code"] = x.code.astype(str).str.upper().str.strip(); x["invoice"] = x.invoice.astype(str)
    x = x[x.code.str.match(r"^\d{5}[A-Z]{0,2}$")]                              # drops postage, fees and test codes
    c = x[x.invoice.str.startswith("C") & (x.quantity < 0)]
    s = x[~x.invoice.str.startswith("C") & (x.quantity > 0) & (x.price > 0)]
    log["sales lines of real products"] = len(s)
    s, log["sales removed because cancelled later"] = drop_cancelled(s, c)
    s = s.assign(day=s.date.dt.normalize(), value=s.quantity * s.price)
    d = s.groupby(["code", "day"]).agg(units=("quantity", "sum"), value=("value", "sum")).reset_index()
    name = s.dropna(subset=["name"]).groupby("code").name.agg(lambda v: v.astype(str).str.strip().mode().iat[0])
    (ROOT / "data").mkdir(exist_ok=True)
    d.to_csv(ROOT / "data/daily_sales.csv.gz", index=False); name.to_csv(ROOT / "data/names.csv")
    pd.Series(log).to_csv(ROOT / "results/cleaning.csv", header=["lines"], index_label="step")
    print(log, len(d), d.day.min(), d.day.max())


if __name__ == "__main__":
    main(sys.argv[1])
