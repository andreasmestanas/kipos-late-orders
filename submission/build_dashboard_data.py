"""Makes the summary tables behind Team 3's dashboard. They hold counts only:
no customer names, phones, emails, towns or order numbers.
Measured rows come from the 21 Nov snapshot. Cause and plan rows are copied from
analysis/second_analysis_findings.md and analysis/cost_benefit.md.
Run from the project folder: python3 -B -I submission/build_dashboard_data.py
"""
import csv, os, re
from collections import defaultdict
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(HERE, "..", "data", "snapshot-2026-11-21")
OUT = os.path.join(HERE, "dashboard_data")
os.makedirs(OUT, exist_ok=True)
CY = ZoneInfo("Asia/Nicosia")
HOLIDAYS = {date(2026, 10, 1), date(2026, 10, 28)}


def read(name):
    return list(csv.DictReader(open(os.path.join(SNAP, name), encoding="utf-8-sig", newline="")))


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(CY) if s else None


def wd_between(a, b):
    n, d = 0, a
    while d < b:
        d += timedelta(days=1)
        n += d.weekday() < 5 and d not in HOLIDAYS
    return n


def write(name, cols, rows):
    with open(os.path.join(OUT, name), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)


bulky_skus = {r["sku"] for r in read("products.csv") if r["ships_by"] == "transport company"}
orders = []
for o in read("orders.csv"):
    if o["customer_id"] == "C00000" or not o["delivered_at"]:
        continue
    placed, done = ts(o["order_date"]), ts(o["delivered_at"])
    skus = re.findall(r"([A-Z]{2}-\d{3}) x", o["items"])
    group = "Big item" if bulky_skus & set(skus) else {"transfer": "Bank transfer", "card": "Card", "cod": "Cash on delivery"}[o["payment_method"]]
    orders.append(dict(day=placed.date(), month=placed.strftime("%Y-%m"), group=group, late=wd_between(placed.date(), done.date()) > 2))


def count(rows):
    return len(rows), sum(o["late"] for o in rows)


sep = count([o for o in orders if o["month"] == "2026-09"])
octo = count([o for o in orders if o["month"] == "2026-10"])
nov = count([o for o in orders if date(2026, 11, 1) <= o["day"] <= date(2026, 11, 11)])
assert sep == (1081, 188) and octo == (1203, 239) and nov == (500, 125), (sep, octo, nov)
# The published November figure also counts 3 open orders that were already overdue.
nov = (nov[0] + 3, nov[1] + 3)
write("monthly.csv", ["period", "label", "orders", "late", "late_pct", "with_fixes_pct", "status"], [
    ["2026-09", "September", *sep, round(100 * sep[1] / sep[0], 1), 11.5, "complete"],
    ["2026-10", "October", *octo, round(100 * octo[1] / octo[0], 1), 14.4, "complete"],
    ["2026-11", "1–11 November", *nov, round(100 * nov[1] / nov[0], 1), "", "provisional"],
])

weeks = defaultdict(list)
for o in orders:
    weeks[o["day"] - timedelta(days=o["day"].weekday())].append(o)
write("weekly.csv", ["week", "delivered", "late", "late_pct"], [
    [w.isoformat(), *count(weeks[w]), round(100 * count(weeks[w])[1] / count(weeks[w])[0], 1)]
    for w in sorted(weeks) if w <= date(2026, 11, 2)
])

rows = []
for month in ("2026-09", "2026-10"):
    for g in ("Bank transfer", "Big item", "Cash on delivery", "Card"):
        n, late = count([o for o in orders if o["month"] == month and o["group"] == g])
        rows.append([f"{month}|{g}", month, g, n, late, round(100 * late / n, 1)])
write("groups.csv", ["key", "month", "group", "delivered", "late", "late_pct"], rows)

write("causes.csv", ["cause", "late_orders", "share_pct", "low_pct", "high_pct"], [
    ["Bank transfer wait", 100.6, 42.1, 36.5, 47.4], ["Slow courier trip", 37.2, 15.6, 11.4, 19.7],
    ["Missed 15:00 pickup", 31.2, 13.1, 10.4, 15.7], ["Big items", 30.0, 12.6, 8.8, 16.7],
    ["Other failed delivery", 19.6, 8.2, 5.1, 11.9], ["Slow phone or Viber entry", 10.8, 4.5, 2.8, 6.2],
    ["Wrong phone number", 9.7, 4.0, 2.0, 6.6],
])

write("plan.csv", ["option", "avoided", "avoided_note", "cost_month", "cost_note", "decision"], [
    ["Three changes together", 65, "likely 47 to 85", 27.5, "saves about €27.30", "Do now"],
    ["14:00 bank check", 59, "part of the three", 0, "if it fits existing hours", "Do now"],
    ["Phone number read-back", 6, "part of the three", 20, "saves about €27.30", "Do now"],
    ["Honest big-item times", 0, "makes the promise true", 7.5, "€90 once, over 12 months", "Do now"],
    ["Retail card link", 5, "more, about 22 on its own", 29, "", "Backup"],
    ["Phone and Viber form", 5, "more", 37.5, "year 1", "Wait"],
    ["17:00 courier pickup", 23, "more", 180, "", "Wait"],
    ["Delivery van", 50, "on its own", 2550, "less €4.50 per parcel carried", "Wait"],
])
for f in sorted(os.listdir(OUT)):
    print(f"--- {f}")
    print(open(os.path.join(OUT, f), encoding="utf-8").read().rstrip())
