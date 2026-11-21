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
