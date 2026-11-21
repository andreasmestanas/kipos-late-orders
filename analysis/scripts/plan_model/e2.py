import sys;sys.path.insert(0,'.')
from base import *
# rule edge: delivered on non-working day after deadline
bad=[o for o in dl if o["delivered_at"].date()>add_wd(o["order_date"].date(),2)]
print("strict late",len(bad),"script late",sum(o["late"] for o in dl))
dif=[o for o in dl if (o["delivered_at"].date()>add_wd(o["order_date"].date(),2))!=o["late"]]
print("differ",len(dif),Counter(o["month"] for o in dif),Counter(o["delivered_at"].strftime("%a") for o in dif),[o["order_id"] for o in dif][:12])
print("deliv weekday",Counter(o["delivered_at"].strftime("%a") for o in dl))
print("deliv on hol",Counter(o["delivered_at"].date() for o in dl if o["delivered_at"].date() in HOL))
print("hr",sorted(Counter(o["delivered_at"].hour for o in dl).items()))
# UTC date vs CY date effect
u=0
for o in dl:
    a=o["order_date"].astimezone(timezone.utc).date();b=o["delivered_at"].astimezone(timezone.utc).date()
    u+= (wdb(a,b)>2)!=o["late"]
print("late flips if UTC",u)
# admin/system events
adm=defaultdict(list)
for o in orders:
    for e in o["ev"]:
        if e["resource"]=="admin" or e["role"]=="System" and e["activity"]!="Payment confirmed": adm[o["order_id"]].append((e["activity"],e["resource"],e["timestamp"]))
print(len(adm));[print(k,o) for k,o in list(adm.items())[:6]]
print(Counter(e["resource"] for v in ev.values() for e in v if e["role"]=="System"))
print(Counter((e["activity"],e["resource"]) for v in ev.values() for e in v if e["resource"]=="admin"))
# test events / events for unknown
ids={o["order_id"] for o in orders};print("ev not in orders",len(set(ev)-ids),list(set(ev)-ids)[:3])
# time-order anomalies
an=Counter()
for o in orders:
    for x,y in zip(o["ev"],o["ev"][1:]):
        pass
    p=first(o,"Packed");h=first(o,"Handed to courier") or first(o,"Handed to transport company") or first(o,"Collected")
    pk=first(o,"Picked");d=o["delivered_at"];pay=[e["t"] for e in o["ev"] if e["activity"]=="Payment confirmed"]
    if pk and p and p<pk:an["pack<pick"]+=1
    if p and h and h<p:an["hand<pack"]+=1
    if h and d and d<h:an["del<hand"]+=1
    if pay and pk and pk<pay[0]:an["pick<pay"]+=1
    if o["created_at"]<o["order_date"]:an["created<order"]+=1
    if len(pay)>1:an["multipay"]+=1
print(an)
print("delivered but status?",Counter(o["status"] for o in orders if o["delivered_at"]),Counter(o["status"] for o in orders if first(o,"Delivered") or first(o,"POD received")))
print("cod pay confirmed by",Counter((o["payment_method"],e["role"]) for o in orders for e in o["ev"] if e["activity"]=="Payment confirmed"))
# handover hour
for name in("Handed to courier","Handed to transport company","Collected","Out for delivery","Out with driver","Delivered","Delivery failed"):
    h=[e["t"] for v in ev.values() for e in v if e["activity"]==name]
    print(name,len(h),sorted(Counter(x.hour for x in h).items()),Counter(x.strftime("%a") for x in h))
tr=[e["t"] for o in orders if o["payment_method"]=="transfer" for e in o["ev"] if e["activity"]=="Payment confirmed"]
print("trans conf",sorted(Counter(x.hour for x in tr).items()),Counter(x.strftime('%a') for x in tr), "med",st.median(x.hour*60+x.minute for x in tr))
print("res",Counter(e["resource"] for o in orders if o["payment_method"]=="transfer" for e in o["ev"] if e["activity"]=="Payment confirmed"))
# hand minutes on same day: pickup time stats
hm=[x.hour*60+x.minute for v in ev.values() for e in v if e["activity"]=="Handed to courier" for x in [e["t"]]]
print("hand min p5,50,95",sorted(hm)[len(hm)//20],st.median(hm),sorted(hm)[len(hm)*19//20])
# packed to hand; which handover times by packed time
# dup
seen=defaultdict(list)
for o in orders: seen[(o["customer_id"],o["items"])].append(o)
dup=[(a["order_id"],b["order_id"],a["channel"],b["channel"],a["status"],b["status"]) for v in seen.values() for i,a in enumerate(v) for b in v[i+1:] if abs((a["order_date"]-b["order_date"]).total_seconds())<2*86400]
print("dups any channel",len(dup),Counter((d[2],d[3]) for d in dup));print(dup[:12])
print("total mismatch",sum(abs(sum(q*p for _,q,p in o["skus"])-o["total"])>.01 for o in orders),"zero/neg",sum(o["total"]<=0 for o in orders))
print("phone mismatch contact vs customer",pct(sum(o["contact_phone"]!=cust[o["customer_id"]]["phone"] for o in orders),len(orders)))
print("district vs postcode weird", Counter((o["ship_postcode"][:1],o["ship_district"]) for o in orders).most_common(14))
print("customer dupes by phone",len(cust)-len({c["phone"] for c in cust.values()}), "by email",len(cust)-len({c["email"] for c in cust.values()}))
print("trade by name?",Counter(c["account_type"] for c in cust.values()))
