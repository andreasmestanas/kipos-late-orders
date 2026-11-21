import sys;sys.path.insert(0,'.')
from engine import *
from math import log,erf,sqrt
Phi=lambda z:.5*(1+erf(z/sqrt(2)))
CHK=(16,0)
hrs=lambda a,b:(b-a).total_seconds()/3600
Tr=[o for o in dl if o["payment_method"]=="transfer" and o["conf"] and not o["bulky"]]
def interval(o):
    d=o["conf"].date();hi=at(d,*CHK)
    if o["conf"]<hi: hi=o["conf"]
    pv=d-timedelta(days=1)
    while not is_wd(pv):pv-=timedelta(days=1)
    lo=max(o["order_date"],at(pv,*CHK))
    if lo>=hi: lo=o["order_date"]
    return lo,hi
for o in Tr:o["iv"]=interval(o)
def F(x,mu,s): return Phi((log(x)-mu)/s) if x>0 else 0
def ll(mu,s):
    t=0
    for o in Tr:
        a,b=hrs(o["order_date"],o["iv"][0]),hrs(o["order_date"],o["iv"][1])
        p=F(b,mu,s)-F(a,mu,s);t+=log(max(p,1e-9))
    return t
best=max(((ll(m/10,s/10),m/10,s/10) for m in range(-10,50,2) for s in range(4,30,2)))
MU,SG=best[1],best[2]
print("lognormal lag fit: median h",round(2.71828**MU,2),"sigma",SG)
def pA(o,T):   # lognormal clock model
    a,b=hrs(o["order_date"],o["iv"][0]),hrs(o["order_date"],o["iv"][1]);x=hrs(o["order_date"],T)
    if x<=a:return 0.
    if x>=b:return 1.
    den=F(b,MU,SG)-F(a,MU,SG)
    return (F(x,MU,SG)-F(a,MU,SG))/den if den>1e-9 else (x-a)/(b-a)
def bh(a,b):   # banking hours 09-16 weekdays between a,b
    t=0.;d=a.date()
    while d<=b.date():
        if is_wd(d):
            s=max(a,at(d,9));e=min(b,at(d,16))
            if e>s:t+=hrs(s,e)
        d+=timedelta(days=1)
    return t
def pB(o,T):   # uniform over banking hours
    a,b=o["iv"];tot=bh(a,b)
    if T<=a:return 0.
    if T>=b:return 1.
    return bh(a,T)/tot if tot>0 else 0.
def outcome(o,P,cut):
    return cf(o,{"cut":cut,"paytime":{o["order_id"]:P}})<=2 if P else cf(o,{"cut":cut})<=2
def check_sc(rows,T_hm,cut,pfun):
    "extra bank check at T_hm each working day; payments landed by then are confirmed then"
    av=0.
    for o in rows:
        if not o["late"]:continue
        if o["payment_method"]=="transfer" and not o["bulky"] and o["conf"]:
            T=at(o["conf"].date(),*T_hm);p=pfun(o,T) if T<o["conf"] else 0.
            av+=p*outcome(o,T,cut)+(1-p)*outcome(o,None,cut)
        else:
            av+=outcome(o,None,cut)
    return av
def link(rows,adopt,cut,pfun):
    "card link: customer pays when they would have paid; confirmation instant; packed 30 min later"
    av=0.
    for o in rows:
        if not o["late"]:continue
        if o["payment_method"]=="transfer" and not o["bulky"] and o["conf"]:
            d=o["conf"].date();T=at(d,14,30)
            p=pfun(o,T) if T<o["conf"] else 0.
            hit=p*outcome(o,T,cut)+(1-p)*outcome(o,None,cut)
            av+=adopt*hit+(1-adopt)*outcome(o,None,cut)
        else: av+=outcome(o,None,cut)
    return av
for mth in("2026-10","2026-09"):
    R=[o for o in dl if o["month"]==mth];n=sum(o["late"] for o in R)
    print(f"\n#### {mth} late {n}")
    base15=sum(outcome(o,None,(15,0)) for o in R if o["late"])
    print("base fixed (should be 0):",base15)
    for lab,cut in(("17:00",(17,0)),("16:45 margin",(16,45))):
        s=[o for o in R if o["late"] and outcome(o,None,cut)]
        print(f"pickup {lab}: fixes {len(s)} | by group",Counter("transfer" if o["payment_method"]=="transfer" and not o["bulky"] else "other" for o in s))
    tl=[o for o in R if o["late"] and o["payment_method"]=="transfer" and not o["bulky"]]
    print("late non-bulky transfers",len(tl),"| fixed by 17:00 alone",sum(outcome(o,None,(17,0)) for o in tl),"| share",round(sum(outcome(o,None,(17,0)) for o in tl)/len(tl),3))
    print("  late transfers: packed same day as confirm",sum(o["P"].date()==o["conf"].date() for o in tl),"; packed <=17:00 same day",sum(o["P"].date()==o["conf"].date() and o["P"]<=at(o["P"].date(),17) for o in tl))
    for nm,pf in(("A lognormal",pA),("B bank-hours",pB)):
        print(f" arrival model {nm}")
        for T in((14,0),(13,0),(11,0),(9,30)):
            print(f"   extra check {T[0]}:{T[1]:02d} @15:00 pickup avoids {check_sc(R,T,(15,0),pf):.0f}; with 17:00 pickup {check_sc(R,T,(17,0),pf):.0f}")
        for a in(.3,.5,.7,1):
            print(f"   card link adoption {a:.0%}: @15:00 {link(R,a,(15,0),pf):.0f}; with 17:00 {link(R,a,(17,0),pf):.0f}")
    print(" full removal of transfer wait (upper bound)",sum(cf(o,{"pay":1})<=2 for o in R if o["late"]))
    print(" read-back: wrong number",sum(cf(o,{"failW":1})<=2 for o in R if o["late"]),"| other failures upper",sum(cf(o,{"failO":1})<=2 for o in R if o["late"]))
    print(" entry delay upper",sum(cf(o,{"entry":1})<=2 for o in R if o["late"]),"phone",sum(cf(o,{"entry":1})<=2 for o in R if o["late"] and o["channel"]=="phone"),"viber",sum(cf(o,{"entry":1})<=2 for o in R if o["late"] and o["channel"]=="viber"))
    # retry: failed orders with retry gap>1 fixed by retrying next working day
    def rg(o):
        k=0
        for i,e in enumerate(o["ev"]):
            if e["activity"] in("Delivery failed","Failed attempt"):
                nx=[x for x in o["ev"][i+1:] if x["activity"] in("Out for delivery","Out with driver")]
                if nx:k+=max(0,wdb(e["t"].date(),nx[0]["t"].date())-1)
        return k
    print(" retry next-day rule fixes",sum(o["wd"]-rg(o)<=2 for o in R if o["late"] and not o["bulky"] and o["F"] and rg(o)>0),"of failed-late",sum(o["late"] and bool(o["F"]) for o in R))
    print(" same-day second attempt (all failures -1 day) fixes",sum(o["wd"]-1<=2 for o in R if o["late"] and not o["bulky"] and o["F"]))
    # van: Limassol+Nicosia, non-bulky: packed by 17:00 goes next morning, transit exactly 1, failures stay
    v=[o for o in R if o["late"] and o["ship_district"] in("Limassol","Nicosia") and not o["bulky"]]
    def van(o,fix_fail=False):
        H=hday(o["P"],(17,0));w=o["wd"]-(wdb(H,o["H0"]) if H<o["H0"] else 0)
        ex=o["transit"]-1
        if not o["F"] or fix_fail:w-=ex
        return w<=2
    print(" van reach late in L+N non-bulky",len(v),"| of which transfers",sum(o["payment_method"]=="transfer" for o in v),"| van fixes",sum(van(o) for o in v),"| if also no failures",sum(van(o,True) for o in v))
OC=[o for o in orders if o["month"]=="2026-10" and o["status"]!="cancelled"]
tv=sum(o["total"] for o in OC if o["payment_method"]=="transfer");ret=sum(o["total"] for o in OC if o["payment_method"]=="transfer" and o["acct"]=="retail")
print("\nOct transfer value",round(tv),"fee",round(tv*.016),"retail transfer value",round(ret),"fee",round(ret*.016),"n transfers",sum(o["payment_method"]=="transfer" for o in OC),"retail",sum(o["payment_method"]=="transfer" and o["acct"]=="retail" for o in OC))
ln=[o for o in OC if o["ship_district"] in("Limassol","Nicosia") and not o["bulky"]]
print("L+N parcels Oct",len(ln),"fees",len(ln)*4.5,"per wd (20)",len(ln)/20,"L",sum(o["ship_district"]=="Limassol" for o in ln),"N",sum(o["ship_district"]=="Nicosia" for o in ln))
print("L+N cod parcels",sum(o["payment_method"]=="cod" for o in ln))
print("mean total all",round(st.mean(o["total"] for o in OC),2),"median",st.median(o["total"] for o in OC))
print("Oct working days",sum(is_wd(date(2026,10,d)) for d in range(1,32)),"Sep",sum(is_wd(date(2026,9,d)) for d in range(1,31)))
# Nicosia Rapid
NR=[o for o in orders if any(e["resource"]=="Nicosia Rapid" for e in o["ev"])]
print("\nNicosia Rapid orders",len(NR),Counter(o["status"] for o in NR),Counter(o["ship_district"] for o in NR),"first",min(o["order_date"] for o in NR).date(),"last",max(o["order_date"] for o in NR).date())
nd=[o for o in NR if o["delivered_at"]];print(" late",pct(sum(o["late"] for o in nd),len(nd)),"pay",Counter(o["payment_method"] for o in nd),"wd",Counter(o["wd"] for o in nd),"transit",Counter(o["transit"] for o in nd))
st0=min(o["order_date"] for o in NR)
cmp=[o for o in dl if o["ship_district"]=="Nicosia" and o not in NR and o["order_date"]>=st0 and not o["bulky"]]
print(" Akti Nicosia non-bulky same period",pct(sum(o["late"] for o in cmp),len(cmp)),"excl transfers",pct(sum(o["late"] for o in cmp if o["payment_method"]!="transfer"),sum(o["payment_method"]!="transfer" for o in cmp)), "transit",Counter(o["transit"] for o in cmp if not o["F"]))
