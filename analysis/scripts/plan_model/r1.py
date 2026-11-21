import sys,random;sys.path.insert(0,'.')
from optlib import *
from itertools import combinations,product
from math import comb,factorial
# ---------- 1 TREND
for o in orders:o["dead"]=add_wd(o["order_date"].date(),2)
SNAP=max(max(e["t"] for e in v) for v in ev.values())
def lo(o):
    t=[e["t"] for e in o["ev"] if e["activity"] in("Out for delivery","Out with driver")];return max(t) if t else None
STK={o["order_id"] for o in orders if o["status"]=="shipped" and lo(o) and (SNAP-lo(o)).days>=10}
print("stuck",len(STK));print("status in deadline-passed cohort",Counter(o["status"] for o in orders if o["dead"]<=date(2026,11,20)))
def rate(rows,mode):
    k=n=0
    for o in rows:
        if o["status"] in("cancelled","returned","pending_payment"):continue
        if o["order_id"] in STK:
            if mode=="a":continue
            n+=1;k+= 1 if mode=="b" else (lo(o).date()>o["dead"]);continue
        if o["delivered_at"]:n+=1;k+=o["delivered_at"].date()>o["dead"]
        else:
            if mode=="deliv":continue
            n+=1;k+=1
    return k,n
for lab,lim in(("deadline<=20 Nov",lambda o:o["dead"]<=date(2026,11,20)),("matured: Nov orders to 11 Nov",lambda o:o["order_date"].date()<=date(2026,11,11))):
    print(lab)
    R={m:[o for o in orders if o["month"]==m and lim(o)] for m in("2026-09","2026-10","2026-11")}
    for md,nm in(("a","stuck excl"),("b","stuck late"),("c","stuck on time if out<=deadline"),("deliv","delivered only, no open")):
        print(f"  {nm:<34}"," ".join(f"{m[5:]}:{rate(x,md)[0]}/{rate(x,md)[1]}={rate(x,md)[0]/rate(x,md)[1]:.1%}" for m,x in R.items()))
    print("  open non-stuck in cohort",{m[5:]:sum((not o["delivered_at"]) and o["status"] not in("cancelled","returned","pending_payment") and o["order_id"] not in STK for o in x) for m,x in R.items()})
print("Nov 1-11 vs Sep/Oct 1-11, delivered-only:",{m[5:]:"%d/%d"%rate([o for o in orders if o["month"]==m and o["order_date"].day<=11],"deliv") for m in("2026-09","2026-10","2026-11")})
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
for mth in("2026-10","2026-09"):
    R=[o for o in dl if o["month"]==mth];n=sum(o["late"] for o in R);print(f"\n{mth} late {n}/{len(R)}")
    for T in((13,0),(14,0)):
        print(" check",T,{k:round(sum(pack(o,covers(T,*v)) for o in [])+sum(pack(o,CV) for o in R),1) for k,v in SC.items() for CV in [covers(T,*v)]})
    CV={k:covers((14,0),*v) for k,v in SC.items()}
    for nm,kw in (("check14 only",{}),("check14+readback70",{"rb":.7}),("check14+rb+form50",{"rb":.7,"en":.5})):
        print(" ",nm,{k:round(sum(pack(o,CV[k],**kw) for o in R),1) for k in SC})
    for a in(.3,.5,.8):
        print(f"  +retail link {a:.0%} on check14+rb+form",{k:round(sum(pack(o,CV[k],rb=.7,en=.5,a=a) for o in R),1) for k in SC})
    print("  ranges rb.5/en.25 and rb.9/en.75 (central arrival)",round(sum(pack(o,CV['central'],rb=.5,en=.25) for o in R),1),round(sum(pack(o,CV['central'],rb=.9,en=.75) for o in R),1))
    print("  with 17:00 added",{k:round(sum(pack(o,CV[k],rb=.7,en=.5,cut=(17,0)) for o in R),1) for k in SC})
OC=[o for o in orders if o["month"]=="2026-10" and o["status"]!="cancelled" and o["payment_method"]=="transfer" and o["acct"]=="retail"]
print("retail transfer Oct n",len(OC),"value",round(sum(o["total"] for o in OC),2),"fee full",round(sum(o["total"] for o in OC)*.016,2))
# ---------- 5 towns
print("\nTOWNS")
TW=("Tsada","Polis Chrysochous","Kathikas")
base=[o for o in dl if not o["bulky"] and not o["F"]]
print("distinct ship towns",len({o["ship_town"] for o in orders}),"with >=15 eligible",sum(c>=15 for c in Counter(o["ship_town"] for o in base).values()))
def slow(x):return sum(o["transit"]>1 for o in x),len(x)
for m in("2026-09","2026-10","2026-11"):
    a=[o for o in base if o["month"]==m and o["ship_town"] in TW];b=[o for o in base if o["month"]==m and o["ship_town"] not in TW]
    a2=[o for o in a if o["payment_method"]!="transfer"];b2=[o for o in b if o["payment_method"]!="transfer"]
    print(m,"slow 3 towns %d/%d"%slow(a),"rest %d/%d"%slow(b),"| excl transfer %d/%d"%slow(a2),"rest %d/%d"%slow(b2),"| late excl transfer %d/%d vs %d/%d"%(sum(o["late"] for o in a2),len(a2),sum(o["late"] for o in b2),len(b2)))
for t in TW:print(t,{m[5:]:"%d/%d"%slow([o for o in base if o["ship_town"]==t and o["month"]==m and o["payment_method"]!="transfer"]) for m in("2026-09","2026-10","2026-11")})
def binp(k,n,p):return sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(k,n+1))
tw=Counter(o["ship_town"] for o in base);rest=[o for o in base if o["ship_town"] not in TW];p0=slow(rest)[0]/slow(rest)[1]
ps=sorted((binp(sum(o["transit"]>1 for o in base if o["ship_town"]==t),n,p0),t) for t,n in tw.items())
print("towns tested",len(tw),"Bonferroni threshold",.05/len(tw),"smallest p",[(f"{p:.1e}",t) for p,t in ps[:5]])
# holdout: choose towns on Sep+Oct, test Nov
tr=[o for o in base if o["month"]!="2026-11"];te=[o for o in base if o["month"]=="2026-11"]
pick=[t for t,n in Counter(o["ship_town"] for o in tr).items() if n>=10 and sum(o["transit"]>1 for o in tr if o["ship_town"]==t)/n>=.25]
print("towns flagged on Sep+Oct only",pick,"Nov test: flagged %d/%d"%slow([o for o in te if o["ship_town"] in pick]),"rest %d/%d"%slow([o for o in te if o["ship_town"] not in pick]))
# ---------- 6 waterfall reconcile
C=["bulky","pay","failW","failO","entry","cut","transit"]
def sc(S):
    c={k:1 for k in S if k!="cut"}
    if "cut" in S:c["cut"]=(17,0)
    return c
def lead(o):
    if o["bulky"]:return "Bulky"
    if o["payment_method"]=="transfer":return "Transfer"
    if o["F"] and o["W"]:return "Failed wrong no."
    if o["F"]:return "Failed other"
    if o["channel"]!="web" and o["entry_h"]>4:return "Entry>4h"
    if o["created_at"].hour>=15 and is_wd(o["created_at"].date()):return "After 15:00"
    return "Other/courier"
L=[o for o in dl if o["late"]]
print("\nlead rule all",Counter(lead(o) for o in L));print("lead rule Oct",Counter(lead(o) for o in L if o["month"]=="2026-10"))
print("late non-bulky no-failure orders with transit>1 (exact definition of slow transit present)",sum(not o["bulky"] and not o["F"] and o["transit"]>1 for o in L),"by lead class",Counter(lead(o) for o in L if not o["bulky"] and not o["F"] and o["transit"]>1))
rem=list(L);S=[];at7=None
for k in C:
    S.append(k);fx=[o for o in rem if cf(o,sc(S))<=2];ids={o["order_id"] for o in fx};rem=[o for o in rem if o["order_id"] not in ids]
    if k=="transit":print("my 77 by lead class",len(fx),Counter(lead(o) for o in fx))
def shap(rows,cutv=(17,0)):
    def scc(S):
        c={k:1 for k in S if k!="cut"}
        if "cut" in S:c["cut"]=cutv
        return c
    res=[]
    for o in rows:
        val={frozenset(s):cf(o,scc(s))<=2 for r in range(8) for s in combinations(C,r)};phi={}
        for k in C:
            oth=[x for x in C if x!=k];t=0
            for r in range(7):
                w=factorial(r)*factorial(6-r)/factorial(7)
                for s in combinations(oth,r):t+=w*(val[frozenset(s)|{k}]-val[frozenset(s)])
            phi[k]=t
        res.append(phi)
    return res
OL=[o for o in L if o["month"]=="2026-10"]
sh=shap(OL);print("Oct Shapley",{k:round(sum(p[k] for p in sh),1) for k in C},"sum",round(sum(sum(p.values()) for p in sh),2))
sh2=shap(OL,(16,45));print("Oct Shapley with pickup counted only if packed by 16:45",{k:round(sum(p[k] for p in sh2),1) for k in C})
random.seed(347);bs={k:[] for k in C}
for _ in range(2000):
    s=random.choices(sh,k=len(sh))
    for k in C:bs[k].append(sum(p[k] for p in s)/len(s))
print("Oct share 95% bootstrap",{k:(round(100*sum(p[k] for p in sh)/len(sh),1),round(100*sorted(v)[50],1),round(100*sorted(v)[1949],1)) for k,v in bs.items()})
# ---------- 7 van
seen=defaultdict(list)
for o in orders:seen[(o["customer_id"],o["tracking_no"])].append(o)
drop={sorted(v,key=lambda o:o["order_id"])[1]["order_id"] for k,v in seen.items() if k[1] and len(v)>1}
van=[o for o in orders if o["month"]=="2026-10" and o["ship_district"] in("Limassol","Nicosia") and not o["bulky"] and o["status"]!="cancelled"]
real=[o for o in van if o["tracking_no"] and o["order_id"] not in drop]
cd=sum(o["payment_method"]=="cod" for o in real)
print("\nVan Oct: non-cancelled",len(van),"shipped,dedup",len(real),"cod",cd)
fee=4.5*len(real);cf_=2.5*cd;print("courier fee",fee,"cod fee",cf_,"avg saved/parcel with cod",round((fee+cf_)/len(real),3))
print("break-even parcels: fee only",round(2550/4.5,1),f"={2550/4.5/len(real):.1%}","per wd",round(2550/4.5/20,1),"| with cod",round(2550/((fee+cf_)/len(real)),1),f"={2550/((fee+cf_)/len(real))/len(real):.1%}","per wd",round(2550/((fee+cf_)/len(real))/20,1))
