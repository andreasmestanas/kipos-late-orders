"""Independent lateness analysis for Kipos Home (Team 3).

Rule: an order is late if it is delivered after the end of the 2nd working day
after the day it was ordered (Cyprus time). Working days = Mon-Fri minus public
holidays. Delivered orders only. Test customer C00000 excluded.
Run: python3 -I analysis/lateness_check.py data/
"""
import csv, sys, statistics as st, re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, date, time
from zoneinfo import ZoneInfo

CY = ZoneInfo("Asia/Nicosia")
HOLIDAYS = {date(2026, 10, 1), date(2026, 10, 28)}
D = sys.argv[1] if len(sys.argv) > 1 else "data/"

def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(CY) if s else None

def is_wd(d):
    return d.weekday() < 5 and d not in HOLIDAYS

def add_wd(d, n):
    while n:
        d += timedelta(days=1)
        if is_wd(d):
            n -= 1
    return d

def wd_between(a, b):
    """working days after a's date up to and including b's date"""
    n, d = 0, a
    while d < b:
        d += timedelta(days=1)
        n += is_wd(d)
    return n

prod = {r["sku"]: r for r in csv.DictReader(open(D + "products.csv", encoding="utf-8-sig"))}
cust = {r["id"]: r for r in csv.DictReader(open(D + "customers.csv", encoding="utf-8-sig"))}
orders = list(csv.DictReader(open(D + "orders.csv", encoding="utf-8-sig")))
print("orders in snapshot:", len(orders), "| test customer orders:", sum(o["customer_id"] == "C00000" for o in orders))
orders = [o for o in orders if o["customer_id"] != "C00000"]

for o in orders:
    for c in ("order_date", "created_at", "delivered_at"):
        o[c] = ts(o[c])
    o["skus"] = [(m[0], int(m[1]), float(m[2])) for m in re.findall(r"([A-Z]{2}-\d{3}) x(\d+) @([\d.]+)", o["items"])]
    o["bulky"] = any(prod.get(s, {}).get("ships_by") == "transport company" for s, _, _ in o["skus"])
    o["month"] = o["order_date"].strftime("%Y-%m")
    o["acct"] = cust.get(o["customer_id"], {}).get("account_type", "?")
    o["entry_h"] = (o["created_at"] - o["order_date"]).total_seconds() / 3600
    if o["delivered_at"]:
        o["wd"] = wd_between(o["order_date"].date(), o["delivered_at"].date())
        o["late"] = o["wd"] > 2

# integrity checks
print("unknown skus:", sum(s not in prod for o in orders for s, _, _ in o["skus"]),
      "| unknown customers:", sum(o["customer_id"] not in cust for o in orders),
      "| dup order ids:", len(orders) - len({o["order_id"] for o in orders}),
      "| total mismatches:", sum(abs(sum(q * p for _, q, p in o["skus"]) - float(o["total"])) > 0.01 for o in orders))

dl = [o for o in orders if o["delivered_at"]]

def table(title, key, rows=dl, month=None):
    rows = [o for o in rows if month is None or o["month"] == month]
    g = defaultdict(list)
    for o in rows:
        g[key(o)].append(o)
    tot_late = sum(o["late"] for o in rows) or 1
    print(f"\n{title}" + (f" ({month})" if month else ""))
    print(f"  {'group':<28}{'deliv':>6}{'late':>6}{'late%':>7}{'share':>7}{'med wd':>7}")
    for k in sorted(g, key=str):
        x = g[k]; L = sum(o["late"] for o in x)
        print(f"  {str(k):<28}{len(x):>6}{L:>6}{L/len(x):>7.1%}{L/tot_late:>7.0%}{st.median(o['wd'] for o in x):>7}")

table("By month", lambda o: o["month"])
for m in ("2026-09", "2026-10", "2026-11"):
    table("Three groups", lambda o: "bulky" if o["bulky"] else ("transfer" if o["payment_method"] == "transfer" else "other (card/cod)"), month=m)
table("Payment", lambda o: o["payment_method"], month="2026-10")
table("Channel", lambda o: o["channel"], month="2026-10")
table("Account type", lambda o: o["acct"], month="2026-10")
table("Transfer x account", lambda o: (o["payment_method"] == "transfer", o["acct"]), month="2026-10")
table("District (non-bulky, non-transfer)", lambda o: o["ship_district"],
      rows=[o for o in dl if not o["bulky"] and o["payment_method"] != "transfer"], month="2026-10")
table("Weekday ordered (non-bulky, non-transfer)", lambda o: o["order_date"].strftime("%u%a"),
      rows=[o for o in dl if not o["bulky"] and o["payment_method"] != "transfer"], month="2026-10")
table("Created vs 15:00 / 17:00, card+cod non-bulky, weekdays",
      lambda o: "<15" if o["created_at"].hour < 15 else ("15-17" if o["created_at"].hour < 17 else "17+"),
      rows=[o for o in dl if not o["bulky"] and o["payment_method"] != "transfer" and is_wd(o["created_at"].date())], month="2026-10")
ph = [o for o in dl if o["channel"] in ("phone", "viber") and not o["bulky"] and o["payment_method"] != "transfer"]
table("Phone/Viber non-bulky non-transfer: entry delay", lambda o: "entered <=4h" if o["entry_h"] <= 4 else "entered >4h", rows=ph, month="2026-10")

print("\nEntry delay hours (median / p90):")
for ch in ("web", "phone", "viber"):
    x = sorted(o["entry_h"] for o in orders if o["channel"] == ch)
    print(f"  {ch:<6} median {st.median(x):.1f}  p90 {x[int(.9*(len(x)-1))]:.1f}  n={len(x)}")

# bulky: working days
b = [o for o in dl if o["bulky"] and o["month"] == "2026-10"]
print("\nBulky Oct working days:", sorted(Counter(o["wd"] for o in b).items()),
      "| delivered weekdays:", Counter(o["delivered_at"].strftime("%a") for o in b))

# transfer: when delivered relative to order
t = [o for o in dl if o["payment_method"] == "transfer" and not o["bulky"] and o["month"] == "2026-10"]
print("Transfer non-bulky Oct working days:", sorted(Counter(o["wd"] for o in t).items()))
c = [o for o in dl if o["payment_method"] == "card" and not o["bulky"] and o["month"] == "2026-10"]
print("Card non-bulky Oct working days:    ", sorted(Counter(o["wd"] for o in c).items()))

# COD returns
for m in ("2026-09", "2026-10", "2026-11"):
    cod = [o for o in orders if o["payment_method"] == "cod" and o["month"] == m and o["status"] in ("delivered", "returned")]
    print(f"COD {m}: returned {sum(o['status']=='returned' for o in cod)} of {len(cod)}  | returns all methods:",
          dict(Counter(o["payment_method"] for o in orders if o["status"] == "returned" and o["month"] == m)))

# money for options
oc = [o for o in orders if o["month"] == "2026-10" and o["status"] != "cancelled"]
tv = sum(float(o["total"]) for o in oc if o["payment_method"] == "transfer")
print(f"\nOct transfer value €{tv:,.0f} -> 1.6% card fee €{tv*.016:,.0f}/month | avg order €{st.mean(float(o['total']) for o in oc):.1f}")
ln = [o for o in oc if o["ship_district"] in ("Limassol", "Nicosia") and not o["bulky"]]
print(f"Oct Limassol+Nicosia non-bulky parcels: {len(ln)} -> courier €{len(ln)*4.5:,.0f}")
late_oct = [o for o in dl if o["month"] == "2026-10" and o["late"]]
print("Oct late in Limassol/Nicosia, non-transfer non-bulky (van reach):",
      sum(o["ship_district"] in ("Limassol", "Nicosia") and not o["bulky"] and o["payment_method"] != "transfer" for o in late_oct),
      "| all Limassol/Nicosia late:", sum(o["ship_district"] in ("Limassol", "Nicosia") for o in late_oct))

# duplicates: same customer, same items, phone/viber, within 2 days
seen = defaultdict(list)
for o in orders:
    seen[(o["customer_id"], o["items"])].append(o)
dups = [(a["order_id"], b["order_id"]) for v in seen.values() for i, a in enumerate(v) for b in v[i+1:]
        if abs((a["order_date"] - b["order_date"]).total_seconds()) < 2 * 86400 and {a["channel"], b["channel"]} <= {"phone", "viber"}]
print("possible double entries (phone/viber, same cust+items, <2 days):", len(dups), dups[:10])

# stuck orders
now = datetime.now(CY)
stuck = [(o["order_id"], o["status"], o["payment_method"], round((now - o["order_date"]).days)) for o in orders
         if o["status"] in ("processing", "packed", "shipped", "pending_payment") and (now - o["order_date"]).days > 10]
print("open >10 days:", len(stuck), stuck[:12])
