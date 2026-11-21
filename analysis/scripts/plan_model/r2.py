import sys;sys.path.insert(0,'.')
from optlib import *
from itertools import product
from math import comb,sqrt
# ---------- 2 bank check replay
Ndl=[o for o in orders if first(o,"Packed")]
nonT=defaultdict(list)
for o in Ndl:
    if o["payment_method"]!="transfer":nonT[first(o,"Packed").date()].append(first(o,"Packed"))
bat=defaultdict(list)
for o in Tr:bat[o["conf"].date()].append(o)
first_conf={}
for o in orders:
    if o["payment_method"]=="transfer" and first(o,"Payment confirmed"):
        d=first(o,"Payment confirmed").date();t=first(o,"Payment confirmed");first_conf[d]=min(first_conf.get(d,t),t)
def covers(T,pf,cap,lag):
    "per order: probability that money was there at T AND order can be packed by 15:00 within free packing slots"
    out={}
    for d,v in bat.items():
        Tt=at(d,*T);slots=cap*(at(d,15)-Tt).total_seconds()/3600-sum(Tt<=x<at(d,15) for x in nonT[d]);slots=max(0,slots);used=0.
        for o in sorted(v,key=lambda x:x["conf"]):
            off=o["conf"]-first_conf[d];p=pf(o,Tt) if Tt>o["order_date"] else 0.
            if Tt+off+timedelta(minutes=lag)>at(d,15):out[o["order_id"]]=0.;continue
            f=min(1.,max(0.,(slots-used)/p)) if p>0 else 0.
            used+=p*f;out[o["order_id"]]=p*f
    return out
SC={"low":(pB,8,44),"central":(pB,10,36),"high":(pA,11,29)}
def linkp(o):
    T=at(o["conf"].date(),14,20)
    return pB(o,T) if T>o["order_date"] else 0.
def pack(o,cv,rb=0,en=0,a=0,cut=(15,0)):
    if not o["late"]:return 0.
    tot=0.
    W=[(1,rb),(0,1-rb)] if o.get("W") and rb else [(0,1.)]
    E_=[(1,en),(0,1-en)] if o["channel"] in("phone","viber") and en else [(0,1.)]
    for (w,x),(e,y) in product(W,E_):
        c={"cut":cut}
        if w:c["failW"]=1
        if e:c["entry"]=1
        base=cf(o,c)<=2;val=base
        if o["payment_method"]=="transfer" and not o["bulky"] and o["conf"]:
            q=dict(c);q["paytime"]={o["order_id"]:at(o["conf"].date(),14,0)};v=cf(q and o,q)<=2
            pc=cv.get(o["order_id"],0.)
            val=pc*v+(1-pc)*base
            if a and o["acct"]=="retail":
                pl=linkp(o);val=a*(max(pl,pc)*v+(1-max(pl,pc))*base)+(1-a)*val
        tot+=x*y*val
    return tot
for o in orders:o["dead"]=add_wd(o["order_date"].date(),2)
SNAP=max(max(e["t"] for e in v) for v in ev.values())
def lo(o):
    t=[e["t"] for e in o["ev"] if e["activity"] in("Out for delivery","Out with driver")];return max(t) if t else None
STK={o["order_id"] for o in orders if o["status"]=="shipped" and lo(o) and (SNAP-lo(o)).days>=10}
def wil(k,n,z=1.96):
    p=k/n;d=1+z*z/n;c=(p+z*z/2/n)/d;h=z*sqrt(p*(1-p)/n+z*z/4/n/n)/d;return f"{k}/{n}={p:.1%} [{c-h:.1%},{c+h:.1%}]"
def elig(o): return o["status"] not in("cancelled","returned","pending_payment") and o["order_id"] not in STK
def miss(o): return not(o["delivered_at"] and o["delivered_at"].date()<=o["dead"])
def seg(o): return "bulky" if o["bulky"] else "transfer" if o["payment_method"]=="transfer" else "other"
M={"09":[o for o in orders if o["month"]=="2026-09" and elig(o)],"10":[o for o in orders if o["month"]=="2026-10" and elig(o)],"11":[o for o in orders if o["month"]=="2026-11" and o["order_date"].date()<=date(2026,11,11) and elig(o)]}
print("PUBLISH BASIS (stuck, returned, cancelled, unpaid excluded; Nov orders to 11th; overdue open = late)")
for m,x in M.items():print(m,wil(sum(miss(o) for o in x),len(x)),"open",sum(not o["delivered_at"] for o in x))
print("same days 1-11:",{m:wil(sum(miss(o) for o in x if o["order_date"].day<=11),sum(o["order_date"].day<=11 for o in x)) for m,x in M.items()})
mx={};rt={}
for m,x in M.items():
    mx[m]={s:sum(seg(o)==s for o in x)/len(x) for s in("transfer","other","bulky")};rt[m]={s:sum(miss(o) for o in x if seg(o)==s)/sum(seg(o)==s for o in x) for s in mx[m]}
    print(m,"mix",{s:round(100*v,1) for s,v in mx[m].items()},"rate",{s:round(100*v,1) for s,v in rt[m].items()})
for m in("10","11"):print(m,"at Sep rates",round(100*sum(mx[m][s]*rt["09"][s] for s in mx[m]),1),"at Sep mix",round(100*sum(mx["09"][s]*rt[m][s] for s in mx[m]),1))
for mth in("2026-10","2026-09"):
    R=[o for o in dl if o["month"]==mth];n=sum(o["late"] for o in R);CV={k:covers((14,0),*v) for k,v in SC.items()}
    print(mth,"late",n,"of",len(R))
    for nm,kw in(("PKG rb+form+check+link50",dict(rb=.7,en=.5,a=.5)),("PKG+17:00",dict(rb=.7,en=.5,a=.5,cut=(17,0))),("PKG+17:00 packed by 16:45",dict(rb=.7,en=.5,a=.5,cut=(16,45))),("17:00 alone",dict(cut=(17,0)))):
        v={k:sum(pack(o,CV[k] if nm!="17:00 alone" else {},**kw) for o in R) for k in SC}
        print(f"  {nm:<28}",{k:round(x,1) for k,x in v.items()},"late% ",{k:round(100*(n-x)/len(R),1) for k,x in v.items()})
base=[o for o in dl if not o["bulky"] and not o["F"]]
rest0=[o for o in base if o["ship_town"] not in("Tsada","Polis Chrysochous","Kathikas","Agros","Omodos")];p0=sum(o["transit"]>1 for o in rest0)/len(rest0)
def binp(k,n,p):return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
tw=Counter(o["ship_town"] for o in base);print("baseline",round(p0,4),"towns",len(tw),"threshold",round(.05/len(tw),5))
sig=[]
for t,c in tw.items():
    k=sum(o["transit"]>1 for o in base if o["ship_town"]==t);p=binp(k,c,p0)
    if p<.05/len(tw):sig.append(t);print(" ",t,next(o["ship_district"] for o in base if o["ship_town"]==t),f"{k}/{c}",f"p={p:.1e}")
print("sig set",len(sig))
for m in("2026-09","2026-10","2026-11"):
    x=[o for o in base if o["month"]==m and o["payment_method"]!="transfer"];a=[o for o in x if o["ship_town"] in sig];b=[o for o in x if o["ship_town"] not in sig]
    print(m,"excl transfer/bulky/failed slow",f"{sum(o['transit']>1 for o in a)}/{len(a)}",f"rest {sum(o['transit']>1 for o in b)}/{len(b)}")
a=[o for o in base if o["ship_town"] in sig];b=[o for o in base if o["ship_town"] not in sig]
print("all months slow",f"{sum(o['transit']>1 for o in a)}/{len(a)}",f"rest {sum(o['transit']>1 for o in b)}/{len(b)}")
al=[o for o in dl if o["ship_town"] in sig];print("delivered",len(al),"late",sum(o["late"] for o in al),"Oct delivered",sum(o["month"]=="2026-10" for o in al),"late fixed by normal transit all/Oct",sum(cf(o,{"transit":1})<=2 for o in al if o["late"]),sum(cf(o,{"transit":1})<=2 for o in al if o["late"] and o["month"]=="2026-10"))
