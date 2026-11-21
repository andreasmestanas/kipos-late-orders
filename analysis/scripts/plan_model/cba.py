import json, os, re, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ".")
src = open("r2.py", encoding="utf-8").read().split('for o in orders:o["dead"]')[0]
exec(src)

CALLS = "../../../data/snapshot-2026-11-21/calls/transcripts.jsonl"
SCEN = ("low", "central", "high")
CV = {k: covers((14, 0), *v) for k, v in SC.items()}
MARGIN_LOW, MARGIN_HIGH = 58 * .35 - 4.5, 58 * .35
RATES = {"none": 0, "30-day central": .055, "30-day upper": .117, "1 in 4": .25, "1 in 2": .5}

STEPS = [
    ("14:00 bank check", dict(), 0, 100),
    ("Phone read-back", dict(rb=.7), 20, 20),
    ("Retail card link", dict(rb=.7, a=.5), 29, 29),
    ("Phone/Viber form", dict(rb=.7, a=.5, en=.5), 37.5, 37.5),
    ("17:00 pickup", dict(rb=.7, a=.5, en=.5, cut=(17, 0)), 180, 180),
]
BULKY_COST = 7.5

def run(month, **kw):
    R = [o for o in dl if o["month"] == month]
    return {k: sum(pack(o, CV[k], **kw) for o in R) for k in SCEN}, len(R), sum(o["late"] for o in R)

def wrong_number(month):
    return sum(1 for o in dl if o["month"] == month and o.get("W"))

def chase_cost(month="2026-10"):
    rx = re.compile(r"παρ[ηά]γγειλ|παραγγε[ιί]λαμε|παραγγελία|κάναμε|ordered|order from|placed an order|our order|κούριερ|courier|τηλεφώνησα|μιλήσαμε", re.I)
    n, secs = 0, 0
    for line in open(CALLS, encoding="utf-8"):
        c = json.loads(line)
        cust = [l for l in c["text"].splitlines() if l.startswith("CUSTOMER:")]
        if c["start_time"][:7] == month and c["direction"] == "incoming" and rx.search(" ".join(cust[:2])):
            n += 1
            secs += c["duration_s"]
    return n, secs

out = {}
for month in ("2026-10", "2026-09"):
    prev = {k: 0 for k in SCEN}
    rows = []
    base_n = base_late = None
    for name, kw, c0, c1 in STEPS:
        total, n, late = run(month, **kw)
        base_n, base_late = n, late
        rows.append(dict(step=name, added={k: round(total[k] - prev[k], 1) for k in SCEN}, cumulative={k: round(total[k], 1) for k in SCEN}, late_pct={k: round(100 * (late - total[k]) / n, 1) for k in SCEN}, cost_low=c0, cost_high=c1))
        prev = total
    out[month] = dict(n=base_n, late=base_late, wrong_number=wrong_number(month), steps=rows)

oct_steps = out["2026-10"]["steps"]
calls_n, call_secs = chase_cost()
late = out["2026-10"]["late"]
wn = out["2026-10"]["wrong_number"]
retry_saving = wn * .7 * 3
print("October wrong-number orders", wn, "| retry saving/month", round(retry_saving, 2))
print("October chase calls in sample", calls_n, "minutes", round(call_secs / 60, 1), "| cost at EUR10/h", round(call_secs / 3600 * 10, 2))
print("contribution per order low/high", MARGIN_LOW, MARGIN_HIGH)

print("\nSTEP BY STEP, October | Sep central added")
for r, s in zip(oct_steps, out["2026-09"]["steps"]):
    print(r["step"], "added", r["added"], "cum", r["cumulative"]["central"], "late%", r["late_pct"], "| Sep added", s["added"]["central"], "| cost", r["cost_low"], r["cost_high"])

def row(label, avoided, cost, hard=0):
    be_low = max(0, cost - hard) / (avoided * MARGIN_HIGH) if avoided else None
    be_high = max(0, cost - hard) / (avoided * MARGIN_LOW) if avoided else None
    nets = {k: round(avoided * v * MARGIN_LOW + hard - cost) for k, v in RATES.items()}
    print(f"{label}: avoided {avoided:.0f}, cost {cost:.2f}, hard {hard:.2f}, break-even orders kept per late avoided {be_low:.3f}-{be_high:.3f} (1 in {1/be_high if be_high else float('inf'):.1f}) | net/month at EUR15.80 {nets}")

print("\nEACH STEP ON ITS OWN MARGINAL")
for r in oct_steps:
    h = retry_saving if r["step"] == "Phone read-back" else 0
    for c in sorted({r["cost_low"], r["cost_high"]}):
        row(f"{r['step']} @EUR{c}", r["added"]["central"], c, h)

def package(upto, check_cost, scen="central", extra_bulky=True):
    s = oct_steps[upto]
    cost = check_cost + sum(x["cost_low"] for x in oct_steps[1:upto + 1]) + (BULKY_COST if extra_bulky else 0)
    return s["cumulative"][scen], cost

print("\nPACKAGES")
for label, upto in (("Stage 1: check + read-back + bulky wording", 1), ("Full plan: + link + form", 3), ("Full plan + 17:00", 4)):
    for cc in (0, 100):
        for sc in SCEN:
            a, c = package(upto, cc, sc)
            row(f"{label} | check EUR{cc} | {sc}", a, c, retry_saving)

print("\nYEAR VIEW (full plan, EUR100 check): year 1", 12 * 194, "| year 2+ recurring", 12 * (100 + 20 + 29))
print("Year view (full plan, EUR0 check): year 1", 12 * 94, "| year 2+ recurring", 12 * 49)

print("\nVAN")
for share in (.5, 567 / 750, 1):
    p = 750 * share
    fee = p * 4.5
    cod = 202 * share * 2.5
    print(f"carries {p:.0f} parcels ({p/20:.1f}/working day): fee only net {fee-2550:.0f}, with COD fee saved net {fee+cod-2550:.0f}")
json.dump(out, open("cba.json", "w"), indent=1)
