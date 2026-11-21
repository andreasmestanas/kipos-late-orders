import sys;sys.path.insert(0,'.')
from engine import *
print("median packing lag min",LAG)
N=[o for o in dl if not o["bulky"]]
print("H0 == actual handover day",pct(sum(o["H0"]==o["H"].date() for o in N),len(N)))
bad=[o for o in N if o["H0"]!=o["H"].date()]
print(Counter((o["payment_method"],(o["H"].date()-o["H0"]).days) for o in bad).most_common(8))
print("Collected couriers:",Counter(o["H"].hour for o in N if first(o,"Collected")))
print("baseline replay late",sum(cf(o,{})>2 for o in dl))
# fail details
F=[o for o in N if o["F"]]
print("F n",len(F),"late",sum(o["late"] for o in F),"W",sum(o["W"] for o in F),"W late",sum(o["late"] for o in F if o["W"]))
print("all-failed orders incl non-delivered",sum(1 for o in orders if fails(o)),Counter(o["status"] for o in orders if fails(o)),"wrong all",Counter(o["status"] for o in orders if wrong(o)), Counter(o["channel"] for o in orders if wrong(o)))
gaps=[]
for o in F:
    es=o["ev"]
    for i,e in enumerate(es):
        if e["activity"] in("Delivery failed","Failed attempt"):
            nx=[x for x in es[i+1:] if x["activity"] in("Out for delivery","Out with driver")]
            if nx: gaps.append(wdb(e["t"].date(),nx[0]["t"].date()))
print("retry gap wd after failure",Counter(gaps))
print("failed Akti vs wrong: fix before redispatch",Counter((o["W"],o["transit"]) for o in F))
print("late|fail by would-be baseline (F removed)",pct(sum(cf(o,{"failW":1,"failO":1})>2 for o in F if o["late"]),sum(o["late"] for o in F)))
