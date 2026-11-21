import sys;sys.path.insert(0,'.')
from engine import *
from math import sqrt
SNAP=max(max(e["t"] for e in v) for v in ev.values());print("snapshot last event",SNAP)
def seg(o): return "bulky" if o["bulky"] else "transfer" if o["payment_method"]=="transfer" else "other"
def wil(k,n,z=1.96):
    p=k/n;d=1+z*z/n;c=(p+z*z/2/n)/d;h=z*sqrt(p*(1-p)/n+z*z/4/n/n)/d;return f"{p:.1%} [{c-h:.1%},{c+h:.1%}]"
# Q3 cohort: every non-cancelled order whose deadline has passed; on-time is fully observed
for o in orders:o["dead"]=add_wd(o["order_date"].date(),2)
LASTD=date(2026,11,20)
coh=[o for o in orders if o["status"]!="cancelled" and o["dead"]<=LASTD]
def missed(o): return not(o["delivered_at"] and o["delivered_at"].date()<=o["dead"])
print("\nQ3 uncensored cohort (deadline <= 20 Nov, all non-cancelled, missed = not delivered by deadline)")
for excl,lab in((False,"incl returned+stuck as missed"),(True,"delivered only")):
    print(lab)
    for m in("2026-09","2026-10","2026-11"):
        x=[o for o in coh if o["month"]==m and (not excl or o["delivered_at"])]
        print(" ",m,len(x),sum(missed(o) for o in x),wil(sum(missed(o) for o in x),len(x)))
print("Nov cohort last order date",max(o["order_date"].date() for o in coh if o["month"]=="2026-11"))
print("by segment (cohort, delivered+open, excl returned)")
SG=("transfer","other","bulky");rt={};mx={}
for m in("2026-09","2026-10","2026-11"):
    x=[o for o in coh if o["month"]==m and o["status"]!="returned"]
    mx[m]={s:sum(seg(o)==s for o in x)/len(x) for s in SG}
    rt[m]={s:sum(missed(o) for o in x if seg(o)==s)/max(1,sum(seg(o)==s for o in x)) for s in SG}
    print(" ",m,len(x),{s:(f"{mx[m][s]:.1%}",f"{rt[m][s]:.1%}",sum(seg(o)==s for o in x)) for s in SG},"tot",round(sum(mx[m][s]*rt[m][s] for s in SG)*100,1))
for m in("2026-10","2026-11"):
    print(m,"at Sep rates",round(100*sum(mx[m][s]*rt["2026-09"][s] for s in SG),1),"at Sep mix",round(100*sum(mx["2026-09"][s]*rt[m][s] for s in SG),1))
# same but Nov only comparable days (1-18 of each month)
print("first-18-days comparison, delivered-only rule, cohort")
for m in("2026-09","2026-10","2026-11"):
    x=[o for o in coh if o["month"]==m and o["order_date"].day<=18 and o["status"]!="returned"]
    print(" ",m,len(x),wil(sum(missed(o) for o in x),len(x)),"bulky share",f"{sum(o['bulky'] for o in x)/len(x):.1%}")
wk=defaultdict(lambda:[0,0,0,0])
for o in coh:
    if o["status"]=="returned":continue
    w=o["order_date"].isocalendar()[1];wk[w][0]+=1;wk[w][1]+=missed(o)
    if seg(o)=="other":wk[w][2]+=1;wk[w][3]+=missed(o)
print("weekly n, missed%, 'other' missed%:",[(w,v[0],round(100*v[1]/v[0]),round(100*v[3]/max(v[2],1))) for w,v in sorted(wk.items())])
# Q4 stuck
out=[o for o in orders if o["status"]=="shipped"]
def lastout(o):
    t=[e["t"] for e in o["ev"] if e["activity"] in("Out for delivery","Out with driver")];return max(t) if t else None
stuck=[o for o in out if lastout(o) and (SNAP-lastout(o)).days>=10]
print("\nQ4 stuck",len(stuck),"age range",min((SNAP-lastout(o)).days for o in stuck),max((SNAP-lastout(o)).days for o in stuck))
print(" last activity",Counter(o["ev"][-1]["activity"] for o in stuck),"courier",Counter(e["resource"] for o in stuck for e in o["ev"] if e["activity"]=="Out for delivery"))
pool=[o for o in orders if lastout(o) and o["status"] in("delivered","shipped","returned") and lastout(o)<=SNAP-timedelta(days=10)]
print(" pool (went out >=10d ago)",len(pool),"stuck rate",f"{len(stuck)/len(pool):.2%}")
def chi(key):
    g=defaultdict(lambda:[0,0])
    for o in pool:
        k=key(o);g[k][0]+=1;g[k][1]+=o in stuck
    T=len(pool);S=len(stuck);x=0
    for a,b in g.values():
        e=a*S/T;x+=(b-e)**2/e+((a-b)-(a-e))**2/(a-e) if a>e else 0
    return x,len(g)-1,{str(k):f"{v[1]}/{v[0]}={v[1]/v[0]:.1%}" for k,v in sorted(g.items(),key=lambda z:str(z[0]))}
sset={o["order_id"] for o in stuck}
for o in pool:o["_s"]=o["order_id"] in sset
def chi2(key):
    g=defaultdict(lambda:[0,0])
    for o in pool:g[key(o)][0]+=1;g[key(o)][1]+=o["_s"]
    T=len(pool);S=len(stuck);x=0
    for a,b in g.values():
        e=a*S/T;f=a-e;x+=(b-e)**2/e+((a-b)-f)**2/f
    return round(x,1),len(g)-1,{str(k):f"{v[1]}/{v[0]}={v[1]/v[0]:.1%}" for k,v in sorted(g.items(),key=lambda z:str(z[0]))}
for lab,key in(("district",lambda o:o["ship_district"]),("pay",lambda o:o["payment_method"]),("channel",lambda o:o["channel"]),("acct",lambda o:o["acct"]),("bulky",lambda o:o["bulky"]),("month",lambda o:o["month"]),("failed",lambda o:bool(fails(o))),("out weekday",lambda o:lastout(o).strftime("%a")),("out hour",lambda o:lastout(o).hour)):
    print(" ",lab,chi2(key))
d=Counter(lastout(o).date() for o in stuck);print(" top out-dates",d.most_common(6),"distinct days",len(d))
dp=Counter(lastout(o).date() for o in pool);print(" max daily stuck rate",max((d[k]/dp[k],k.isoformat(),d[k],dp[k]) for k in d))
print(" value €",round(sum(o["total"] for o in stuck)),"prepaid",sum(o["payment_method"]!="cod" for o in stuck),"prepaid €",round(sum(o["total"] for o in stuck if o["payment_method"]!="cod")),"cod",sum(o["payment_method"]=="cod" for o in stuck),"cod €",round(sum(o["total"] for o in stuck if o["payment_method"]=="cod")))
print(" tracking prefix",Counter(o["tracking_no"][:2] for o in stuck))
nl=[o for o in orders if o["customer_id"] in {s["customer_id"] for s in stuck} and o["order_date"]>min(s["order_date"] for s in stuck)]
later=sum(any(x["customer_id"]==s["customer_id"] and x["order_date"]>s["order_date"] and x["status"]!="cancelled" for x in orders) for s in stuck)
print(" stuck customers who ordered again later",later,"of",len(stuck))
dd=[o for o in pool if o["delivered_at"]]
ag=sum(any(x["customer_id"]==s["customer_id"] and x["order_date"]>s["order_date"] and x["status"]!="cancelled" for x in orders) for s in dd);print(" delivered pool reorder",pct(ag,len(dd)))
for m in("2026-09","2026-10"):
    a=[o for o in dl if o["month"]==m];k=sum(o["late"] for o in a);s=sum(o["month"]==m for o in stuck);print(f" bound {m}: reported {k/len(a):.1%}; if all stuck on time {k/(len(a)+s):.1%}; all late {(k+s)/(len(a)+s):.1%}; n stuck {s}")
