import sys;sys.path.insert(0,'.')
from optlib import *
from itertools import product
def chatp(o,T):
    # measured from 39 late transfers with a 'paid' chat: 90% by 14:00; scale for check time
    return {(14,0):.897,(14,30):.949,(13,0):.897,(11,0):.769,(9,30):.692}[(T.hour,T.minute)]
def exp(o,pf,chk,cut,bulky,rb,en,link_a=0,retail_only=False):
    if not o["late"]:return 0.
    tot=0.
    wopts=[(1,rb),(0,1-rb)] if o.get("W") and rb else [(0,1.)]
    eopts=[(1,en),(0,1-en)] if o["channel"] in("phone","viber") and en else [(0,1.)]
    for (w,pw),(e,pe) in product(wopts,eopts):
        c={"cut":cut}
        if bulky:c["bulky"]=1
        if w:c["failW"]=1
        if e:c["entry"]=1
        base=cf(o,c)<=2
        if o["payment_method"]=="transfer" and not o["bulky"] and o["conf"]:
            pp=0.;val=base
            if chk:
                T=at(o["conf"].date(),*chk)
                pp=pf(o,T) if T<o["conf"] else 0.
                c2=dict(c);c2["paytime"]={o["order_id"]:T};v2=cf(o,c2)<=2
                val=pp*v2+(1-pp)*base
            if link_a and (not retail_only or o["acct"]=="retail"):
                T=at(o["conf"].date(),14,30);pl=pf(o,T) if T<o["conf"] else 0.
                c3=dict(c);c3["paytime"]={o["order_id"]:T};v3=cf(o,c3)<=2
                vl=pl*v3+(1-pl)*base
                val=link_a*max(val,vl)+(1-link_a)*val
            tot+=pw*pe*val
        else: tot+=pw*pe*base
    return tot
S={"14:00 bank check only":dict(chk=(14,0),cut=(15,0),bulky=0,rb=0,en=0),
"17:00 pickup only":dict(chk=None,cut=(17,0),bulky=0,rb=0,en=0),
"17:00 pickup, 15-min margin":dict(chk=None,cut=(16,45),bulky=0,rb=0,en=0),
"check + 17:00":dict(chk=(14,0),cut=(17,0),bulky=0,rb=0,en=0),
"check + bulky promise":dict(chk=(14,0),cut=(15,0),bulky=1,rb=0,en=0),
"check + bulky + readback(70%)":dict(chk=(14,0),cut=(15,0),bulky=1,rb=.7,en=0),
"PACKAGE: check+bulky+readback70+entry50":dict(chk=(14,0),cut=(15,0),bulky=1,rb=.7,en=.5),
"PACKAGE + 17:00":dict(chk=(14,0),cut=(17,0),bulky=1,rb=.7,en=.5),
"PACKAGE + 17:00 (15-min margin)":dict(chk=(14,0),cut=(16,45),bulky=1,rb=.7,en=.5),
"PACKAGE excl. bulky redefinition":dict(chk=(14,0),cut=(15,0),bulky=0,rb=.7,en=.5),
"retail card link 50% only":dict(chk=None,cut=(15,0),bulky=0,rb=0,en=0,link_a=.5,retail_only=True),
"retail card link 80% only":dict(chk=None,cut=(15,0),bulky=0,rb=0,en=0,link_a=.8,retail_only=True),
"check + retail link 50%":dict(chk=(14,0),cut=(15,0),bulky=0,rb=0,en=0,link_a=.5,retail_only=True),
}
for mth in("2026-10","2026-09"):
    R=[o for o in dl if o["month"]==mth];n=sum(o["late"] for o in R);print(f"\n{mth} late {n} of {len(R)}")
    for k,a in S.items():
        vals=[sum(exp(o,p,**a) for o in R) for p in(pB,chatp,pA)]
        print(f" {k:<44} avoided B/chat/A {vals[0]:5.0f}{vals[1]:6.0f}{vals[2]:6.0f}  remaining late% {100*(n-vals[1])/len(R):.1f}")
OC=[o for o in orders if o["month"]=="2026-10"]
print("\nOct phone+viber orders",sum(o["channel"] in("phone","viber") for o in OC),"fails",sum(bool(fails(o)) for o in OC),"cod orders",sum(o["payment_method"]=="cod" for o in OC))
print("retail transfers late Oct",sum(1 for o in dl if o["month"]=="2026-10" and o["late"] and o["payment_method"]=="transfer" and not o["bulky"] and o["acct"]=="retail"),"trade",sum(1 for o in dl if o["month"]=="2026-10" and o["late"] and o["payment_method"]=="transfer" and not o["bulky"] and o["acct"]=="trade"))
x=[o for o in dl if o["month"]=="2026-10" and o["payment_method"]!="transfer" and not o["bulky"] and o["channel"] in("phone","viber")]
print("Oct entered<=4h late",pct(sum(o["late"] for o in x if o["entry_h"]<=4),sum(o["entry_h"]<=4 for o in x)),">4h",pct(sum(o["late"] for o in x if o["entry_h"]>4),sum(o["entry_h"]>4 for o in x)))
# entry effect controlling for time-of-day ordered
for lab,fn in(("ordered 08-14 weekday",lambda o:is_wd(o["order_date"].date()) and 8<=o["order_date"].hour<14),("other times",lambda o:not(is_wd(o["order_date"].date()) and 8<=o["order_date"].hour<14))):
    y=[o for o in dl if o["payment_method"]!="transfer" and not o["bulky"] and o["channel"] in("phone","viber") and fn(o)]
    print(" ",lab,"<=4h",pct(sum(o["late"] for o in y if o["entry_h"]<=4),sum(o["entry_h"]<=4 for o in y)),">4h",pct(sum(o["late"] for o in y if o["entry_h"]>4),sum(o["entry_h"]>4 for o in y)))
print("returned with a failed attempt",pct(sum(bool(fails(o)) for o in orders if o["status"]=="returned"),sum(o["status"]=="returned" for o in orders)))
print("returned using 'Delivery failed' only",sum(any(e["activity"]=="Delivery failed" for e in o["ev"]) for o in orders if o["status"]=="returned"))
print("failed using 'Delivery failed' only",sum(any(e["activity"]=="Delivery failed" for e in o["ev"]) for o in orders))
print("COD fail by channel",{c:pct(sum(bool(fails(o)) for o in orders if o["payment_method"]=="cod" and o["channel"]==c and first(o,"Out for delivery")),sum(1 for o in orders if o["payment_method"]=="cod" and o["channel"]==c and first(o,"Out for delivery"))) for c in("web","phone","viber")})
oth=[o for o in dl if not o["bulky"] and not o["F"]];pa=[o for o in oth if o["ship_district"]=="Paphos"];re_=[o for o in oth if o["ship_district"]!="Paphos"]
print("Paphos slow",pct(sum(o["transit"]>1 for o in pa),len(pa)),"rest",pct(sum(o["transit"]>1 for o in re_),len(re_)))
print("Paphos late orders fixed by removing slow transit",sum(cf(o,{"transit":1})<=2 for o in dl if o["late"] and o["ship_district"]=="Paphos"),"all",sum(cf(o,{"transit":1})<=2 for o in dl if o["late"]))
print("Paphos by town",Counter(o["ship_town"] for o in pa if o["transit"]>1).most_common(5))
# holidays
for hd in sorted(HOL):
    pre=[o for o in dl if not o["bulky"] and o["payment_method"]!="transfer" and 0<=(hd-o["order_date"].date()).days<=3]
    print("orders 0-3 days before",hd,pct(sum(o["late"] for o in pre),len(pre)))
# double entry
seen=defaultdict(list)
for o in orders: seen[(o["customer_id"],o["items"])].append(o)
du=[(a,b) for v in seen.values() for i,a in enumerate(v) for b in v[i+1:] if abs((a["order_date"]-b["order_date"]).total_seconds())<2*86400]
print("dup same tracking",sum(a["tracking_no"]==b["tracking_no"] for a,b in du),"same delivered day",sum(a["delivered_at"].date()==b["delivered_at"].date() for a,b in du),"same created",sum(a["created_at"]==b["created_at"] for a,b in du),"pay",Counter(a["payment_method"] for a,b in du))
# step medians
def med(a,b):
    x=[(first(o,b)-first(o,a)).total_seconds()/3600 for o in orders if first(o,a) and first(o,b) and first(o,b)>=first(o,a)];return round(st.median(x),1),len(x)
print("packed->handed",med("Packed","Handed to courier"),"handed->out",med("Handed to courier","Out for delivery"),"out->del",med("Out for delivery","Delivered"))
# stuck references
chats=rd("chats.csv");calls=[__import__("json").loads(l) for l in open(R+"calls/transcripts.jsonl",encoding="utf-8")]
