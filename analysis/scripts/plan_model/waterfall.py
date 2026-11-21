import sys;sys.path.insert(0,'.')
from engine import *
C=["bulky","pay","failW","failO","entry","cut","transit"]
L={"bulky":"Bulky/transport","pay":"Transfer payment wait","failW":"Failed: wrong number","failO":"Failed: other","entry":"Phone/Viber entry delay","cut":"Missed 15:00 (17:00 pickup)","transit":"Courier slow transit (no failure)"}
def sc(S):
    c={k:1 for k in S if k!="cut"}
    if "cut" in S:c["cut"]=(17,0)
    return c
def run(rows,title):
    late=[o for o in rows if o["late"]]
    print(f"\n=== {title}: delivered {len(rows)}, late {len(late)}")
    rem=list(late);S=[];print("Waterfall (sequential removal, priority order):")
    tot=0
    for k in C:
        S.append(k);fx=[o for o in rem if cf(o,sc(S))<=2]
        ids={o["order_id"] for o in fx};rem=[o for o in rem if o["order_id"] not in ids]
        n=len(fx);tot+=n;print(f"  {L[k]:<36}{n:>5}{n/len(late):>7.1%}")
    print(f"  {'Residual':<36}{len(rem):>5}{len(rem)/len(late):>7.1%}  total {tot+len(rem)}")
    print("Alone-removal counterfactual:")
    for k in C:
        n=sum(cf(o,sc([k]))<=2 for o in late);print(f"  {L[k]:<36}{n:>5}{n/len(late):>7.1%}")
    # Shapley
    sh=Counter()
    m=len(C)
    for o in late:
        val={}
        for r in range(m+1):
            for s in combinations(C,r):
                val[frozenset(s)]=1 if cf(o,sc(s))<=2 else 0
        if val[frozenset(C)]==0: sh["Residual"]+=1;continue
        for k in C:
            oth=[x for x in C if x!=k]
            for r in range(m):
                for s in combinations(oth,r):
                    w=factorial(r)*factorial(m-r-1)/factorial(m)
                    sh[k]+=w*(val[frozenset(s)|{k}]-val[frozenset(s)])
    print("Shapley attribution (order independent):")
    for k in C+["Residual"]:
        print(f"  {L.get(k,k):<36}{sh[k]:>7.1f}{sh[k]/len(late):>7.1%}")
    return rem
all_rem=run(dl,"ALL months")
oct_=[o for o in dl if o["month"]=="2026-10"]
r=run(oct_,"OCTOBER")
run([o for o in dl if o["month"]=="2026-09"],"SEPTEMBER")
print("\nResidual (all) profile:",Counter((o["payment_method"],o["channel"]) for o in all_rem).most_common(6),"wd",Counter(o["wd"] for o in all_rem))
print("  transit",Counter(o["transit"] for o in all_rem),"H-vs-H0",Counter(o["H"].date()!=o["H0"] for o in all_rem))
for o in all_rem[:6]:
    print("  ",o["order_id"],o["payment_method"],o["channel"],o["order_date"].strftime("%a %H:%M"),o["created_at"].strftime("%a %H:%M"),o["P"].strftime("%a %H:%M"),o["H"].strftime("%a %d %H:%M"),o["delivered_at"].strftime("%a %d"),o["F"])
# reverse priority check
print("\nWeekday of ordering (non-bulky, delivered, all):")
for d in("Mon","Tue","Wed","Thu","Fri","Sat","Sun"):
    x=[o for o in dl if o["order_date"].strftime("%a")==d and not o["bulky"]];print(d,pct(sum(o["late"] for o in x),len(x)),"ex-transfer",pct(sum(o["late"] for o in x if o["payment_method"]!="transfer"),sum(o["payment_method"]!="transfer" for o in x)))
hx=[o for o in dl if not o["bulky"] and o["H0"]!=o["H"].date()]
print("packed<=15:00 yet handed later:",len(hx),"late",sum(o["late"] for o in hx),"dates",Counter(o["H0"].isoformat() for o in hx).most_common(8))
