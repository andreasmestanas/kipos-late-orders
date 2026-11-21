import csv, json, re, statistics as st, sys
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

D, CALLS, OUT = sys.argv[1:4]
CY = ZoneInfo("Asia/Nicosia")
HOL = {date(2026, 10, 1), date(2026, 10, 28)}
RETRY, STAFF_H, CHAT_MIN, PROFIT = 3.0, 10.0, 3.0, 15.80
RATES = {"low": 0.0, "central": 0.055, "high": 0.117}
L = lambda n: list(csv.DictReader(open(f"{D}/{n}.csv", newline="", encoding="utf-8-sig")))
T = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(CY) if s else None
dig = lambda s: (re.sub(r"\D", "", s or "")[-8:] if len(re.sub(r"\D", "", s or "")) >= 8 else "")
wd = lambda d: d.weekday() < 5 and d not in HOL

def deadline(d):
    n = 0
    while n < 2:
        d += timedelta(days=1)
        n += wd(d)
    return d

P = {r["sku"]: r for r in L("products")}
U = {r["id"]: r for r in L("customers")}
O = {r["order_id"]: r for r in L("orders") if r["customer_id"] != "C00000"}
E = defaultdict(list)
for e in L("events"):
    E[e["case_id"]].append(e)

convs = defaultdict(list)
for m in L("chats"):
    convs[m["chat_id"]].append(m)
chat_index = defaultdict(list)
ref_index = defaultdict(set)
for cid, ms in convs.items():
    start = min(T(m["sent_at"]) for m in ms)
    phones = {dig(m["sender_phone"]) for m in ms} - {""}
    text = " ".join(m["text"] for m in ms)
    refs = {m["order_ref"] for m in ms if m["order_ref"]} | {f"KH-{x}" for x in re.findall(r"KH[- ]?(\d{5})", text)}
    for r in refs:
        ref_index[r].add(cid)
    for p in phones:
        chat_index[p].append((start, cid))

late = []
for k, r in O.items():
    if not r["delivered_at"]:
        continue
    od, dl = T(r["order_date"]), T(r["delivered_at"])
    if dl.date() <= deadline(od.date()):
        continue
    fails = sum(e["activity"] in ("Delivery failed", "Failed attempt") for e in E[k])
    phones = {dig(r["contact_phone"]), dig(U[r["customer_id"]]["phone"])} - {""}
    cids = set(ref_index.get(k, set()))
    for p in phones:
        cids |= {c for s, c in chat_index.get(p, []) if od <= s <= dl + timedelta(days=1)}
    bulky = any(P[x.split()[0]]["ships_by"] != "courier" for x in r["items"].split("; "))
    cause = "Big item" if bulky else "Bank transfer" if r["payment_method"] == "transfer" else "Failed delivery" if fails else "Phone/Viber" if r["channel"] != "web" else "Other"
    late.append(dict(order_id=k, month=od.strftime("%Y-%m"), main_group=cause, failed_attempts=fails, chats=len(cids)))

rx = re.compile(r"παρ[ηά]γγειλ|παραγγε[ιί]λαμε|παραγγελία|κάναμε|ordered|order from|placed an order|our order|κούριερ|courier|τηλεφώνησα|μιλήσαμε", re.I)
call_cost = Counter()
for line in open(CALLS, encoding="utf-8"):
    c = json.loads(line)
    cust = [l for l in c["text"].splitlines() if l.startswith("CUSTOMER:")]
    if c["direction"] == "incoming" and rx.search(" ".join(cust[:2])):
        call_cost[T(c["start_time"]).strftime("%Y-%m")] += c["duration_s"] / 3600 * STAFF_H
month_n = Counter(x["month"] for x in late)
for x in late:
    x["failed_cost"] = x["failed_attempts"] * RETRY
    x["chat_cost"] = x["chats"] * CHAT_MIN / 60 * STAFF_H
    x["call_share"] = call_cost[x["month"]] / month_n[x["month"]]
    base = x["failed_cost"] + x["chat_cost"] + x["call_share"]
    x["known_cost"] = base
    for n, v in RATES.items():
        x[f"total_{n}"] = base + v * PROFIT

with open(OUT, "w", newline="", encoding="utf-8") as f:
    cols = ["order_id", "month", "main_group", "failed_attempts", "chats", "failed_cost", "chat_cost", "call_share", "total_low", "total_central", "total_high"]
    w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    for x in sorted(late, key=lambda x: x["order_id"]):
        w.writerow({c: round(x[c], 2) if isinstance(x[c], float) else x[c] for c in cols})

def summ(part, label):
    n = len(part)
    print(f"{label}: n={n} failed {sum(x['failed_cost'] for x in part):.2f} chats {sum(x['chat_cost'] for x in part):.2f} calls {sum(x['call_share'] for x in part):.2f} | total low {sum(x['total_low'] for x in part):.2f} central {sum(x['total_central'] for x in part):.2f} high {sum(x['total_high'] for x in part):.2f} | avg low {sum(x['total_low'] for x in part)/n:.2f} central {sum(x['total_central'] for x in part)/n:.2f} high {sum(x['total_high'] for x in part)/n:.2f}")

summ(late, "All late")
for m in ("2026-09", "2026-10", "2026-11"):
    summ([x for x in late if x["month"] == m], m)
for g in sorted({x["main_group"] for x in late}):
    summ([x for x in late if x["main_group"] == g], g)
vals = sorted(x["total_central"] for x in late)
print("per order central: min", round(vals[0], 2), "median", round(st.median(vals), 2), "p90", round(vals[int(.9 * len(vals))], 2), "max", round(vals[-1], 2))
print("orders with failed attempt", sum(x["failed_attempts"] > 0 for x in late), "| with matched chat", sum(x["chats"] > 0 for x in late))

so = [x for x in late if x["month"] in ("2026-09", "2026-10")]
months = 2
contact = sum(x["chat_cost"] + x["call_share"] for x in so) / len(so)
print("\nSep+Oct late/month", len(so) / months, "| contact cost per late", round(contact, 3))
dn = {n: sum(x[f"total_{n}"] for x in so) / months for n in RATES}
print("DO NOTHING per month", {k: round(v, 2) for k, v in dn.items()}, "per year", {k: round(v * 12) for k, v in dn.items()})
HARD = 27.30
plans = [("Stage 1, no extra pay", 64.8, 27.5, 20.0), ("Stage 1, EUR100", 64.8, 127.5, 120.0), ("Full, no extra pay", 74.45, 94.0, 49.0), ("Full, EUR100", 74.45, 194.0, 149.0), ("Full+17:00, no extra pay", 97.15, 274.0, 229.0), ("Full+17:00, EUR100", 97.15, 374.0, 329.0)]
for name, av, c1, c2 in plans:
    res = {}
    for n, r in RATES.items():
        gross = av * (contact + r * PROFIT) + HARD
        res[n] = dict(month=round(gross - c1, 2), year1=round(12 * (gross - c1)), year2=round(12 * (gross - c2)), left=round(dn[n] - av * (contact + r * PROFIT) - HARD + c1, 2))
    print(name, "avoid", av, res)
