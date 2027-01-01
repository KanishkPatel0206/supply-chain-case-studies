"""Share each state's cars over its largest towns: python src/make_places.py <cities15000.zip> <state_demand.csv>"""
import csv
import sys
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "data"
STATE = dict(zip("02 03 05 07 09 10 11 12 13 16 17 18 19 20 21 22 23 24 25 26 28 29 30 31 33 34 35 36 37 38 39 40 41 52".split(),
    ["Andhra Pradesh", "Assam", "Chandigarh", "Delhi", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu And Kashmir", "Kerala",
     "Maharashtra", "Manipur", "Meghalaya", "Karnataka", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Tamil Nadu",
     "Tripura", "West Bengal", "Sikkim", "Arunachal Pradesh", "Mizoram", "Goa", "Bihar", "Madhya Pradesh", "Uttar Pradesh",
     "Chhattisgarh", "Jharkhand", "Uttarakhand", "Telangana", "Ladakh", "Ut Of Dnh And Dd"]))
TOWNS = 8          # largest towns kept in each state


def main(zip_path, demand_path):
    text = zipfile.ZipFile(zip_path).read("cities15000.txt").decode("utf8")
    rows = [r.split("\t") for r in text.splitlines()]
    rows = [r for r in rows if r[8] == "IN" and r[7] not in ("PPLX", "PPLQ") and r[10] in STATE]
    cars = {r["state"]: int(r["light_motor_vehicles"]) for r in csv.DictReader(open(demand_path, encoding="utf8"))}
    left_out = {k: v for k, v in cars.items() if k not in STATE.values()}
    towns = []
    for code, state in STATE.items():
        top = sorted((r for r in rows if r[10] == code), key=lambda r: -int(r[14]))[:TOWNS]
        pop = sum(int(r[14]) for r in top)
        for i, r in enumerate(top):
            towns.append([r[2], state, float(r[4]), float(r[5]), cars[state] * int(r[14]) / pop, i == 0])
    big = sorted(towns, key=lambda t: -t[4])[:60]
    total = sum(t[4] for t in towns)
    with open(OUT / "towns.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f); w.writerow(["town", "state", "lat", "lon", "share", "can_hold_yard"])
        for t in sorted(towns, key=lambda t: -t[4]):
            w.writerow([*t[:4], f"{t[4] / total:.7f}", int(t in big or t[5])])
    with open(OUT / "map_dots.csv", "w", newline="", encoding="utf8") as f:
        w = csv.writer(f); w.writerow(["lat", "lon"]); w.writerows([[f"{float(r[4]):.2f}", f"{float(r[5]):.2f}"] for r in rows])
    print(len(towns), "towns,", sum(t in big or t[5] for t in towns), "possible yards, left out:", left_out)


if __name__ == "__main__":
    main(*sys.argv[1:])
