import sys;sys.path.insert(0,'.')
from engine import *
chats=rd("chats.csv")
paid=re.compile(r"(πλήρωσα|πληρωσα|έκανα (την |τη )?(κατάθεση|μεταφορά|πληρωμή)|εκανα (την |τη )?(καταθεση|μεταφορα)|έκανα το έμβασμα|μόλις έκανα|έμβασμα|κατάθεση|\bpaid\b|transfer|screenshot|αποδεικτικό)",re.I)
ref=re.compile(r"KH-\d{5}")
oid={o["order_id"]:o for o in orders}
byc=defaultdict(list)
for r in chats:byc[r["chat_id"]].append(r)
link={}
for k,v in byc.items():
    ids=[]
    for m in v:
        ids+=ref.findall(m.get("order_ref","") or "")+ref.findall(m["text"])
    ids=[i for i in dict.fromkeys(ids) if i in oid and oid[i]["payment_method"]=="transfer"]
    if len(ids)!=1:continue
    o=oid[ids[0]]
    for m in v:
        if m["sender"]=="customer" and paid.search(m["text"]):
            t=ts(m["sent_at"])
            cf_=first(o,"Payment confirmed")
            if cf_ and o["order_date"]-timedelta(hours=1)<=t<=cf_: link[o["order_id"]]=(o,t,cf_);break
print("transfers with a customer 'paid' message before confirmation, linked:",len(link))
hrs=[(cf_-t).total_seconds()/3600 for o,t,cf_ in link.values()]
print("message->confirm hours median",round(st.median(hrs),1),"p90",round(sorted(hrs)[int(.9*len(hrs))],1))
sameday=[(o,t,c) for o,t,c in link.values() if t.date()==c.date()]
print("msg same day as confirm",pct(len(sameday),len(link)))
for T in((9,30),(11,0),(13,0),(14,0),(14,30)):
    k=sum(t<=at(c.date(),*T) for o,t,c in link.values())
    print(f" paid-message by {T[0]}:{T[1]:02d} on the confirmation day (incl. earlier days): {pct(k,len(link))}")
L=[x for x in link.values() if x[0]["delivered_at"] and x[0]["late"] and not x[0]["bulky"]]
print("Among those that ended late (non-bulky):",len(L))
for T in((9,30),(11,0),(13,0),(14,0),(14,30)):
    k=sum(t<=at(c.date(),*T) for o,t,c in L)
    print(f"  by {T[0]}:{T[1]:02d}: {pct(k,len(L))}")
print("hour dist of msgs",sorted(Counter(t.hour for _,t,_ in link.values()).items()))
# Does staff action on proof help? confirm same-day after proof before 15:00?
print("paid msg before 14:30 on a wd, confirmed before 15:00 that day",sum(t.hour+t.minute/60<14.5 and is_wd(t.date()) and c.date()==t.date() and c.hour<15 for o,t,c in link.values()))
