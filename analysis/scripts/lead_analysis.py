import csv, json, statistics as st, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

D, OUT = sys.argv[1:3]
CY = ZoneInfo("Asia/Nicosia")
HOL = {date(2026, 10, 1), date(2026, 10, 28)}
L = lambda n: list(csv.DictReader(open(f"{D}/{n}.csv", newline="", encoding="utf-8-sig")))
T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(CY) if s else None
P = {r["sku"]: r for r in L("products")}
C = {r["id"]: r for r in L("customers")}
O = {r["order_id"]: r for r in L("orders") if r["customer_id"] != "C00000"}
E = defaultdict(list)
for e in L("events"):
    E[e["case_id"]].append(e)
for v in E.values():
    v.sort(key=lambda e: e["timestamp"])

wd = lambda d: d.weekday() < 5 and d not in HOL
def deadline(d):
    n = 0
    while n < 2:
        d += timedelta(days=1)
        n += wd(d)
    return d
def first(k, a):
    return next((T(e["timestamp"]) for e in E[k] if e["activity"] == a), None)
def bulky(r):
    return any(P.get(x.split()[0], {}).get("ships_by") != "courier" for x in r["items"].split("; "))

rows = []
for k, r in O.items():
    od, dl = T(r["order_date"]), T(r["delivered_at"])
    if not dl:
        continue
    late = dl.date() > deadline(od.date())
    created = T(r["created_at"])
    entry_h = (created - od).total_seconds() / 3600
    failed = any(e["activity"] == "Delivery failed" for e in E[k])
    fixed = any(e["activity"] == "Contact details corrected" for e in E[k])
    if bulky(r): cause = "Bulky item"
    elif r["payment_method"] == "transfer": cause = "Bank transfer"
    elif failed and fixed: cause = "Failed delivery: wrong number"
    elif failed: cause = "Failed delivery: other"
    elif r["channel"] != "web" and entry_h > 4: cause = "Slow phone/Viber entry"
    elif created.hour >= 15 and wd(created.date()): cause = "Entered after 15:00"
    else: cause = "Other / courier"
    rows.append(dict(k=k, m=od.strftime("%Y-%m"), late=late, cause=cause, pay=r["payment_method"], ch=r["channel"], district=r["ship_district"], acct=C[r["customer_id"]]["account_type"], od=od, failed=failed, week=(od.date() - timedelta(days=od.weekday())).isoformat(), cust=r["customer_id"]))

res = {}
full = [x for x in rows if x["m"] in ("2026-09", "2026-10")]
for name, part in (("Sep+Oct", full), ("Oct", [x for x in rows if x["m"] == "2026-10"]), ("All", rows)):
    n = sum(x["late"] for x in part)
    print(f"\n{name}: delivered {len(part)}, late {n} ({100*n/len(part):.1f}%)")
    for c, a in Counter(x["cause"] for x in part if x["late"]).most_common():
        tot = sum(x["cause"] == c for x in part)
        print(f"  {c}: {a} late = {100*a/n:.1f}% of late | group late rate {100*a/tot:.1f}% of {tot}")
    res[name] = {c: a for c, a in Counter(x["cause"] for x in part if x["late"]).items()}

conf, packed_same, hand_same, before17 = [], 0, 0, 0
for k, r in O.items():
    if r["payment_method"] != "transfer" or bulky(r):
        continue
    p, pk, pa, h = first(k, "Payment confirmed"), first(k, "Picked"), first(k, "Packed"), first(k, "Handed to courier")
    if not (p and pa and h):
        continue
    conf.append(k)
    packed_same += pa.date() == p.date()
    hand_same += h.date() == p.date()
    before17 += pa.date() == p.date() and pa.hour < 17
print(f"\ntransfers (courier items): {len(conf)} | packed same day as confirmed {packed_same} | packed before 17:00 same day {before17} | handed same day {hand_same}")
gaps = []
for k in O:
    p, pk = first(k, "Payment confirmed"), first(k, "Picked")
    if O[k]["payment_method"] == "transfer" and p and pk:
        gaps.append((pk - p).total_seconds() / 3600)
print("hours confirmed -> picked, transfer: median", round(st.median(gaps), 1), "| picked within 40 min", sum(g <= .67 for g in gaps))
print("picking clock (all):", Counter(T(e["timestamp"]).hour for v in E.values() for e in v if e["activity"] == "Picked").most_common(9))

print("\nlate by district (Sep+Oct):")
for d in sorted({x["district"] for x in full}):
    p = [x for x in full if x["district"] == d]
    q = [x for x in p if x["cause"] == "Other / courier"]
    print(f"  {d}: {100*sum(x['late'] for x in p)/len(p):.1f}% of {len(p)} | clean-group late {100*sum(x['late'] for x in q)/max(1,len(q)):.1f}% of {len(q)}")
print("late by account:", {a: round(100*sum(x['late'] for x in full if x['acct']==a)/sum(x['acct']==a for x in full),1) for a in {x['acct'] for x in full}})
print("late by channel:", {a: round(100*sum(x['late'] for x in full if x['ch']==a)/sum(x['ch']==a for x in full),1) for a in {x['ch'] for x in full}})
print("late by order weekday:", {i: round(100*sum(x['late'] for x in full if x['od'].weekday()==i)/sum(x['od'].weekday()==i for x in full),1) for i in range(7)})

cut = datetime(2026, 10, 21, tzinfo=CY)
first_orders = {}
for x in sorted(rows, key=lambda x: x["od"]):
    first_orders.setdefault(x["cust"], x)
all_by = defaultdict(list)
for r in O.values():
    all_by[r["customer_id"]].append(T(r["order_date"]))
for acct in ("retail", "trade"):
    a = {True: [0, 0], False: [0, 0]}
    for c, x in first_orders.items():
        if x["acct"] == acct and x["od"] < cut:
            a[x["late"]][1] += 1
            a[x["late"]][0] += any(x["od"] < t <= x["od"] + timedelta(days=30) for t in all_by[c])
    print(f"reorder within 30d after first order, {acct}: late {a[True]} on-time {a[False]}")

weekly = defaultdict(lambda: [0, 0])
for x in rows:
    weekly[x["week"]][0] += x["late"]
    weekly[x["week"]][1] += 1
json.dump({"weekly": {k: v for k, v in sorted(weekly.items())}, "causes": res}, open(OUT, "w"), indent=1)
print("\nweekly:", [(k[5:], round(100*v[0]/v[1])) for k, v in sorted(weekly.items())])
