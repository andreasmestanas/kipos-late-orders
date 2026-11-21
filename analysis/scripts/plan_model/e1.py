from base import *
print(len(allorders),len(orders),len(dl),sum(o["late"] for o in dl),Counter(o["status"] for o in orders))
print(Counter((o["month"],o["late"]) for o in dl))
c=Counter((e["activity"],e["role"]) for v in ev.values() for e in v)
for k,n in c.most_common():print(k,n)
print(Counter(e["resource"] for v in ev.values() for e in v if e["activity"] in("Delivered","POD received","Out for delivery","Handed to courier")).most_common(12))
print("no events",sum(not o["ev"] for o in orders))
paths=Counter(">".join(e["activity"] for e in o["ev"]) for o in dl)
for p,n in paths.most_common(25):print(n,p)
print("delivered_at vs ev mismatch")
d=[]
for o in dl:
    t=first(o,"Delivered") or first(o,"POD received")
    d.append(None if not t else abs((t-o["delivered_at"]).total_seconds()))
print(sum(x is None for x in d),sum(1 for x in d if x and x>3600),max(x for x in d if x is not None))
print(Counter(o["ship_district"] for o in orders),Counter(o["channel"] for o in orders),Counter(o["payment_method"] for o in orders))
print([ (k,v["name"]) for k,v in prod.items() if v["ships_by"]!="courier"])
