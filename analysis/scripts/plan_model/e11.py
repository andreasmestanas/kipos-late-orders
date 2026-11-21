import sys,json;sys.path.insert(0,'.')
from optlib import *
# 1 duplicates
seen=defaultdict(list)
for o in orders: seen[(o["customer_id"],o["tracking_no"])].append(o)
du=[v for k,v in seen.items() if k[1] and len(v)>1]
print("orders sharing a tracking number & customer:",len(du),"groups; any tracking shared overall:",sum(c>1 for t,c in Counter(o["tracking_no"] for o in orders if o["tracking_no"]).items()))
drop={sorted(v,key=lambda o:o["order_id"])[1]["order_id"] for v in du}
print("pairs",sorted(tuple(x["order_id"] for x in v) for v in du)[:3],"pay",Counter(v[0]["payment_method"] for v in du),"month",Counter(v[0]["month"] for v in du))
for m in("2026-09","2026-10","2026-11"):
    a=[o for o in dl if o["month"]==m];b=[o for o in a if o["order_id"] not in drop]
    print(m,"raw",pct(sum(o["late"] for o in a),len(a)),"dedup",pct(sum(o["late"] for o in b),len(b)))
print("double-charged exposure: transfer/cod value of second entries €",round(sum(o["total"] for o in orders if o["order_id"] in drop)),"by pay",Counter(o["payment_method"] for o in orders if o["order_id"] in drop))
print("second entry events",Counter(">".join(e["activity"] for e in o["ev"])[:60] for o in orders if o["order_id"] in drop).most_common(2))
print("payment confirmed on both?",sum(bool(first(a,"Payment confirmed")) and bool(first(b,"Payment confirmed")) for v in du for a,b in [v[:2]]))
# 2 remote towns
oth=[o for o in dl if not o["bulky"] and not o["F"]]
g=defaultdict(lambda:[0,0,""])
for o in oth:
    x=g[o["ship_town"]];x[0]+=1;x[1]+=o["transit"]>1;x[2]=o["ship_district"]
tb=sorted(((v[1]/v[0],k,v[1],v[0],v[2]) for k,v in g.items() if v[0]>=15),reverse=True)
print("slow-transit rate by town (n>=15), top 12:");[print(f"  {k} ({d}): {s}/{n}={r:.0%}") for r,k,s,n,d in tb[:12]]
print("towns n>=15:",len(tb),"median",round(st.median(r for r,*_ in tb),3))
SLOW=[k for r,k,s,n,d in tb if r>=.25];print("remote set",SLOW)
a=[o for o in oth if o["ship_town"] in SLOW];b=[o for o in oth if o["ship_town"] not in SLOW]
print("remote slow",pct(sum(o["transit"]>1 for o in a),len(a)),"others",pct(sum(o["transit"]>1 for o in b),len(b)))
print("late orders fixed by removing slow transit in remote set",sum(cf(o,{"transit":1})<=2 for o in dl if o["late"] and o["ship_town"] in SLOW),"Oct",sum(cf(o,{"transit":1})<=2 for o in dl if o["late"] and o["ship_town"] in SLOW and o["month"]=="2026-10"))
print("remote all orders/mo Oct",sum(o["ship_town"] in SLOW for o in orders if o["month"]=="2026-10"),"late rate all",pct(sum(o["late"] for o in dl if o["ship_town"] in SLOW),sum(o["ship_town"] in SLOW for o in dl)))
print("remote transit wd when slow",Counter(o["transit"] for o in a))
print("remote slow by delivery weekday",Counter(o["delivered_at"].strftime("%a") for o in a if o["transit"]>1),"all remote",Counter(o["delivered_at"].strftime("%a") for o in a))
# 3 warehouse capacity
pk=defaultdict(Counter);res=defaultdict(set)
for o in orders:
    t=first(o,"Packed")
    if t:
        pk[t.date()][t.hour]+=1
        for e in o["ev"]:
            if e["activity"]=="Packed":res[t.date()].add(e["resource"])
hrs_=defaultdict(list)
for d,c in pk.items():
    if is_wd(d):
        for h in range(8,17):hrs_[h].append(c[h])
print("packs/hour median,p90,max",{h:(st.median(v),sorted(v)[int(.9*len(v))],max(v)) for h,v in hrs_.items()})
print("packers per day",Counter(len(v) for d,v in res.items() if is_wd(d)),"all packers",len({r for v in res.values() for r in v}))
cap=sorted(x for v in hrs_.values() for x in v)[int(.95*sum(len(v) for v in hrs_.values()))]
print("capacity proxy (p95 of hourly packs)",cap)
W=[d for d in pk if is_wd(d)]
Tq=defaultdict(float)
for o in orders:
    if o["payment_method"]=="transfer" and first(o,"Payment confirmed"):Tq[first(o,"Payment confirmed").date()]+=1
print("transfers confirmed per working day: median",st.median(Tq[d] for d in W),"p90",sorted(Tq[d] for d in W)[int(.9*len(W))],"max",max(Tq[d] for d in W))
for T,hh in(((14,0),1),((13,0),2),((11,0),4)):
    tot=dn=0
    for d in W:
        q=Tq[d]*.8  # roughly share paid by check
        used=sum(pk[d][h] for h in range(T[0],15))
        slack=max(0,cap*hh-used)
        tot+=q;dn+=min(q,slack)
    print(f"check {T[0]}:00: slack at capacity proxy covers {dn/tot:.0%} of queue")
# 4 stuck references
out=[o for o in orders if o["status"]=="shipped"]
def lo(o):
    t=[e["t"] for e in o["ev"] if e["activity"] in("Out for delivery","Out with driver")];return max(t) if t else None
stuck={o["order_id"] for o in out if lo(o) and (NOW-lo(o)).days>=10}
ch=defaultdict(list)
for r in rd("chats.csv"):ch[r["chat_id"]].append(r)
hit=defaultdict(set)
for k,v in ch.items():
    for m in v:
        for i in re.findall(r"KH-\d{5}",(m.get("order_ref","") or "")+" "+m["text"]):
            if i in stuck:hit[i].add(k)
print("stuck orders referenced by id in chats",len(hit))
calls=[json.loads(l) for l in open(os.path.dirname(os.path.abspath(__file__))+"/../../../data/snapshot-2026-11-21/calls/transcripts.jsonl",encoding="utf-8")]
c=set()
for x in calls:
    for i in re.findall(r"KH[- ]?\d{5}",x.get("text") or ""):
        i=i.replace(" ","-") if "-" in i or " " in i else "KH-"+i[2:]
        if i in stuck:c.add(i)
print("stuck ids in call transcripts",len(c),"calls with any KH id",sum(bool(re.search(r"KH[- ]?\d{5}",x.get("text") or "")) for x in calls))
print("recorded call ids",len(calls),"direction",Counter(x["direction"] for x in calls))
kw=re.compile(r"16[:.]00|στις 4|4 το απόγευμα|γύρω στις 4|at 4|around 4|4pm|4 pm",re.I)
print("chats with staff stating ~16:00 bank check",sum(any(m["sender"]!="customer" and re.search(r"τράπεζα|bank",m["text"],re.I) and kw.search(m["text"]) for m in v) for v in ch.values()))
