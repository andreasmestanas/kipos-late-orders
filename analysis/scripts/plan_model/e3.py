import sys;sys.path.insert(0,'.')
from base import *
ids={o["order_id"] for o in orders}
x=set(ev)-ids; print(len(x),Counter(r["customer_id"] for r in allorders if r["order_id"] in x), "not in any",len(x-{r["order_id"] for r in allorders}))
print([ (k,[e["activity"] for e in ev[k]]) for k in list(x-{r["order_id"] for r in allorders})[:4]])
def hand(o): return first(o,"Handed to courier") or first(o,"Collected") or first(o,"Handed to transport company")
C=[o for o in dl if not o["bulky"]]
for o in dl:o["h"]=hand(o)
print("no handover",sum(o["h"] is None for o in dl))
def fails(o): return sum(e["activity"] in("Delivery failed","Failed attempt") for e in o["ev"])
# transit wd by handover->delivered, no fail
nf=[o for o in C if fails(o)==0]
print("transit wd nofail",Counter(wdb(o["h"].date(),o["delivered_at"].date()) for o in nf))
print("transit by district",{d:Counter(wdb(o["h"].date(),o["delivered_at"].date()) for o in nf if o["ship_district"]==d).most_common(4) for d in sorted({o["ship_district"] for o in nf})})
f=[o for o in C if fails(o)]
print("transit wd fail",Counter((fails(o),wdb(o["h"].date(),o["delivered_at"].date())) for o in f))
print("order->hand wd by pay",{p:sorted(Counter(wdb(o["order_date"].date(),o["h"].date()) for o in C if o["payment_method"]==p).items()) for p in("card","cod","transfer")})
# transfer details
T=[o for o in orders if o["payment_method"]=="transfer" and first(o,"Payment confirmed")]
for o in T:o["pc"]=first(o,"Payment confirmed");o["pk"]=first(o,"Picked");o["pa"]=first(o,"Packed");o["hh"]=hand(o)
print("order->confirm wd",sorted(Counter(wdb(o["order_date"].date(),o["pc"].date()) for o in T).items()))
print("order hour vs order->confirm wd",sorted(Counter((min(o["order_date"].hour,18)//3*3,wdb(o["order_date"].date(),o["pc"].date())) for o in T).items()))
print("order weekday",Counter(o["order_date"].strftime("%a") for o in T))
g=[(o["pk"]-o["pc"]).total_seconds()/60 for o in T if o["pk"]]
print("confirm->pick min",st.median(g),sorted(g)[len(g)//10],sorted(g)[len(g)*9//10])
g=[(o["pa"]-o["pk"]).total_seconds()/60 for o in T if o["pa"]]
print("pick->pack min",st.median(g),sorted(g)[len(g)//10],sorted(g)[len(g)*9//10])
print("same day pick",pct(sum(o["pk"].date()==o["pc"].date() for o in T if o["pk"]),sum(1 for o in T if o["pk"])))
print("same day packed",pct(sum(o["pa"].date()==o["pc"].date() for o in T if o["pa"]),sum(1 for o in T if o["pa"])))
print("packed clock (same day)",sorted(Counter(o["pa"].hour for o in T if o["pa"] and o["pa"].date()==o["pc"].date()).items()))
print("packed by 17:00 sameday",pct(sum(o["pa"].date()==o["pc"].date() and o["pa"].hour<17 for o in T if o["pa"]),sum(1 for o in T if o["pa"])))
print("handover wd after confirm",sorted(Counter(wdb(o["pc"].date(),o["hh"].date()) for o in T if o["hh"]).items()))
print("pick hour all",sorted(Counter(first(o,"Picked").hour for o in orders if first(o,"Picked")).items()))
print("pack hour all",sorted(Counter(first(o,"Packed").hour for o in orders if first(o,"Packed")).items()))
# non transfer: created to pick and pack
N=[o for o in C if o["payment_method"]!="transfer"]
print("pack->hand wd",sorted(Counter(wdb(first(o,"Packed").date(),o["h"].date()) for o in N).items()))
ct=[(o["h"]-first(o,"Packed")).total_seconds()/3600 for o in N]
g=[(first(o,"Picked")-o["created_at"]).total_seconds()/60 for o in N];print("created->pick med",st.median(g))
print("created->pack by created hr, same day handover?")
tab=defaultdict(Counter)
for o in N:
    if is_wd(o["created_at"].date()): tab[o["created_at"].hour][wdb(o["created_at"].date(),o["h"].date())]+=1
for k in sorted(tab):print(k,dict(sorted(tab[k].items())))
print("packed after 15:00 today but handed today?",pct(sum(first(o,"Packed").date()==o["h"].date() and first(o,"Packed")>o["h"] for o in N),len(N)))
pp=[first(o,"Packed") for o in N if first(o,"Packed").date()==o["h"].date()]
print("latest packed sameday hour",max(pp,key=lambda t:t.hour*60+t.minute).strftime("%H:%M"))
