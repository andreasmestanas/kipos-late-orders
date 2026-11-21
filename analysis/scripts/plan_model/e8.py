import sys;sys.path.insert(0,'.')
from engine import *
from math import sqrt
def seg(o): return "bulky" if o["bulky"] else "transfer" if o["payment_method"]=="transfer" else "other"
# entity resolution for customers via phone (not printed)
par={c:c for c in cust}
def f(x):
    while par[x]!=x: par[x]=par[par[x]];x=par[x]
    return x
byp=defaultdict(list);bye=defaultdict(list)
for k,c in cust.items():
    byp[c["phone"]].append(k);bye[c["email"].lower()].append(k)
print("emails shared by >1 id:",sum(len(v)>1 for v in bye.values()),"phones shared:",sum(len(v)>1 for v in byp.values()))
for v in byp.values():
    for x in v[1:]:par[f(x)]=f(v[0])
E2=lambda o:f(o["customer_id"])
# REPEAT: first delivered order; follow-up window W days from delivery; only orders with full follow-up
END=datetime(2026,11,21,tzinfo=CY)
by=defaultdict(list)
for o in orders:
    if o["status"]!="cancelled":by[E2(o)].append(o)
for v in by.values():v.sort(key=lambda o:o["order_date"])
rows=[]
for k,v in by.items():
    o=v[0]
    if not o["delivered_at"]:continue
    rows.append((o,v))
def rep(o,v,W):
    lim=o["delivered_at"]+timedelta(days=W)
    return any(o["delivered_at"]<x["order_date"]<=lim for x in v[1:])
def tab(W,keyf=lambda o:"all"):
    g=defaultdict(lambda:{True:[0,0],False:[0,0]})
    for o,v in rows:
        if o["delivered_at"]+timedelta(days=W)>END:continue
        k=keyf(o);g[k][o["late"]][0]+=1;g[k][o["late"]][1]+=rep(o,v,W)
    return g
def mh(g):
    n=d=0;var=0
    for k,x in g.items():
        a,b=x[True];c,e=x[False]
        if a==0 or c==0:continue
        N=a+c;w=a*c/N;n+=w*(b/a-e/c);d+=w
        p1=b/a;p0=e/c;var+=w*w*(p1*(1-p1)/a+p0*(1-p0)/c)
    return n/d,sqrt(var)/d
for W in(30,45,60):
    g=tab(W);x=g["all"];a,b=x[True];c,e=x[False]
    print(f"\nW={W}d firsts: late {b}/{a}={b/a:.1%} vs on-time {e}/{c}={e/c:.1%}")
    for nm,key in(("acct",lambda o:o["acct"]),("acct+seg",lambda o:(o["acct"],seg(o))),("acct+seg+month",lambda o:(o["acct"],seg(o),o["month"])),("acct+seg+month+value",lambda o:(o["acct"],seg(o),o["month"],o["total"]>=40))):
        rd,se=mh(tab(W,key));print(f"  MH risk diff late-minus-on-time adj {nm}: {rd*100:+.1f} pts (95% CI {100*(rd-1.96*se):+.1f},{100*(rd+1.96*se):+.1f})")
    for A in("retail","trade"):
        z=tab(W,lambda o:o["acct"]);
        if A in z:
            q=z[A];print(f"  {A}: late {q[True][1]}/{q[True][0]}  on-time {q[False][1]}/{q[False][0]}")
# severity
g=defaultdict(lambda:[0,0])
for o,v in rows:
    if o["delivered_at"]+timedelta(days=45)>END or o["acct"]!="retail":continue
    b=min(o["wd"],5);g[b][0]+=1;g[b][1]+=rep(o,v,45)
print("retail repeat45 by working days to deliver",{k:f"{v[1]}/{v[0]}={v[1]/v[0]:.0%}" for k,v in sorted(g.items())})
# COD
print("\nCOD refusal by first-attempt working day")
cd=[o for o in orders if o["payment_method"]=="cod" and o["status"] in("delivered","returned")]
g=defaultdict(lambda:[0,0])
for o in cd:
    t=[e["t"] for e in o["ev"] if e["activity"] in("Delivery failed","Failed attempt","Delivered","POD received")]
    if not t:continue
    k=min(wdb(o["order_date"].date(),min(t).date()),4);g[k][0]+=1;g[k][1]+=o["status"]=="returned"
print({k:f"{v[1]}/{v[0]}={v[1]/v[0]:.1%}" for k,v in sorted(g.items())})
print("all pay failure rate",{p:pct(sum(bool(fails(o)) for o in orders if o["payment_method"]==p and first(o,"Out for delivery")),sum(1 for o in orders if o["payment_method"]==p and first(o,"Out for delivery"))) for p in("card","cod","transfer")})
fc=[o for o in orders if o["payment_method"]=="cod" and fails(o)]
print("COD failed -> status",Counter(o["status"] for o in fc))
print("returned by pay",Counter(o["payment_method"] for o in orders if o["status"]=="returned"),"€",round(sum(o["total"] for o in orders if o["status"]=="returned")))
print("cod by channel return",{c:pct(sum(o["status"]=="returned" for o in cd if o["channel"]==c),sum(o["channel"]==c for o in cd)) for c in("web","phone","viber")})
print("cod return by value",{b:pct(sum(o["status"]=="returned" for o in cd if (o["total"]>=50)==b),sum((o["total"]>=50)==b for o in cd)) for b in(False,True)})
rc=sum(o["total"] for o in orders if o["status"]=="returned");n=len([o for o in orders if o["status"]=="returned"])
print(f"returns monthly-ish cost: {n} returns; 35% margin lost €{rc*.35:.0f}; fees (€4.5+2.5+3)~€{n*10}")
# District, product, trade, weekday
print("\nDistrict (non-bulky non-transfer, no failure) late; transit>1")
x=[o for o in dl if seg(o)=="other"]
for d in sorted({o["ship_district"] for o in x}):
    s=[o for o in x if o["ship_district"]==d];nf=[o for o in s if not o["F"]]
    print(f" {d}: late {pct(sum(o['late'] for o in s),len(s))}; slow transit {pct(sum(o['transit']>1 for o in nf),len(nf))}; fail {pct(sum(bool(o['F']) for o in s),len(s))}")
print("slow transit by month",{m:pct(sum(o['transit']>1 for o in dl if o['month']==m and not o['F'] and not o['bulky']),sum(1 for o in dl if o['month']==m and not o['F'] and not o['bulky'])) for m in("2026-09","2026-10","2026-11")})
print("slow transit by handover weekday",{d:pct(sum(o['transit']>1 for o in dl if o['H'].strftime('%a')==d and not o['F'] and not o['bulky']),sum(1 for o in dl if o['H'].strftime('%a')==d and not o['F'] and not o['bulky'])) for d in("Mon","Tue","Wed","Thu","Fri")})
cat=defaultdict(lambda:[0,0])
for o in x:
    for s,_,_ in o["skus"]:
        k=prod[s]["category"];cat[k][0]+=1;cat[k][1]+=o["late"]
print("category (non-bulky,non-transfer order-lines)",{k:f"{v[1]}/{v[0]}={v[1]/v[0]:.1%}" for k,v in sorted(cat.items())})
print("acct",{(a,s):pct(sum(o["late"] for o in dl if o["acct"]==a and seg(o)==s),sum(1 for o in dl if o["acct"]==a and seg(o)==s)) for a in("retail","trade") for s in("transfer","other","bulky")})
print("trade share of transfers",pct(sum(o["acct"]=="trade" for o in dl if seg(o)=="transfer"),sum(seg(o)=="transfer" for o in dl)))
print("value",{s:round(sum(o["total"] for o in dl if seg(o)==s and o["month"]=="2026-10")) for s in("transfer","other","bulky")})
bm=defaultdict(Counter)
for o in orders:
    if o["bulky"] and o["status"]!="cancelled":
        for s,q,_ in o["skus"]:
            if prod[s]["ships_by"]!="courier":bm[o["month"]][s]+=q
print("bulky units by month",{m:dict(v) for m,v in sorted(bm.items())})
bk=[o for o in dl if o["bulky"]];print("bulky wd",sorted(Counter(o["wd"] for o in bk).items()),"Hand wd",sorted(Counter(wdb(o['order_date'].date(),o['H'].date()) for o in bk).items()),"H->del wd",sorted(Counter(o['transit'] for o in bk).items()))
print("bulky within 3-7 wd",pct(sum(3<=o["wd"]<=7 for o in bk),len(bk)),"<=5",pct(sum(o["wd"]<=5 for o in bk),len(bk)),"max",max(o["wd"] for o in bk))
print("mixed bulky basket has non-bulky items",pct(sum(any(prod[s]["ships_by"]=="courier" for s,_,_ in o["skus"]) for o in bk),len(bk)))
mix=[o for o in bk if any(prod[s]["ships_by"]=="courier" for s,_,_ in o["skus"])];print(" mixed basket wd",sorted(Counter(o["wd"] for o in mix).items()))
# double-entry
seen=defaultdict(list)
for o in orders: seen[(o["customer_id"],o["items"])].append(o)
du=[(a,b) for v in seen.values() for i,a in enumerate(v) for b in v[i+1:] if abs((a["order_date"]-b["order_date"]).total_seconds())<2*86400]
print("double-entered pairs",len(du),"value of 2nd €",round(sum(b["total"] for a,b in du)),"late pairs",sum(bool(a["late"]) or bool(b["late"]) for a,b in du),"gap hours",sorted(round(abs((a["order_date"]-b["order_date"]).total_seconds())/3600,1) for a,b in du))
# entry
for ch in("phone","viber"):
    x=[o["entry_h"] for o in orders if o["channel"]==ch];print(ch,"entry med",round(st.median(x),1),"p90",round(sorted(x)[int(.9*len(x))],1))
ph=[o for o in dl if o["channel"] in("phone","viber") and seg(o)=="other"]
print("late by entered<=4h",pct(sum(o["late"] for o in ph if o["entry_h"]<=4),sum(o["entry_h"]<=4 for o in ph)),">4h",pct(sum(o["late"] for o in ph if o["entry_h"]>4),sum(o["entry_h"]>4 for o in ph)))
we=[o for o in dl if o["channel"]=="web" and seg(o)=="other"];print("web other late",pct(sum(o["late"] for o in we),len(we)))
for p in("card","cod"):
    print(" web",p,pct(sum(o["late"] for o in we if o["payment_method"]==p),sum(o["payment_method"]==p for o in we)),"fail",pct(sum(bool(o["F"]) for o in we if o["payment_method"]==p),sum(o["payment_method"]==p for o in we)))
