from base import *
from itertools import combinations
from math import factorial
def hand(o): return first(o,"Handed to courier") or first(o,"Collected") or first(o,"Handed to transport company")
def fails(o): return sum(e["activity"] in("Delivery failed","Failed attempt") for e in o["ev"])
def wrong(o): return any(e["activity"]=="Contact details corrected" for e in o["ev"])
def at(d,h,mi=0): return datetime(d.year,d.month,d.day,h,mi,tzinfo=CY)
def nextwd(d): return add_wd(d,1)
def open_from(t):
    "first warehouse moment >= t (Mon-Fri non-holiday 08:00-17:00)"
    d=t.date()
    if is_wd(d) and t<at(d,8): return at(d,8)
    if is_wd(d) and t<=at(d,17): return t
    return at(nextwd(d),8)
LAG=timedelta(minutes=35)  # replaced by measured value in calibrate()
def hday(P,cut=(15,0)):
    d=P.date()
    if is_wd(d) and P<=at(d,*cut): return d
    return nextwd(d)
for o in dl:
    o["P"]=first(o,"Packed");o["H"]=hand(o);o["F"]=fails(o);o["W"]=wrong(o)
    o["transit"]=wdb(o["H"].date(),o["delivered_at"].date())
    o["conf"]=first(o,"Payment confirmed") if o["payment_method"]=="transfer" else None
    o["H0"]=hday(o["P"])
def calibrate():
    global LAG
    x=[(o["P"]-o["created_at"]).total_seconds()/60 for o in dl if o["payment_method"]!="transfer" and not o["bulky"] and is_wd(o["created_at"].date()) and 9<=o["created_at"].hour<14]
    LAG=timedelta(minutes=st.median(x));return st.median(x)
calibrate()
def cf(o,c):
    "working-day count under scenario dict c"
    if o["bulky"]:
        return 2 if c.get("bulky") else o["wd"]
    created=o["order_date"] if c.get("entry") and o["channel"] in("phone","viber") else o["created_at"]
    moved=c.get("entry") and o["channel"] in("phone","viber")
    P=o["P"]
    if o["payment_method"]=="transfer":
        if c.get("pay"):
            P=open_from(created)+LAG
        elif c.get("paytime") and o["order_id"] in c["paytime"]:
            P=open_from(c["paytime"][o["order_id"]])+timedelta(minutes=30)
            if P>o["P"]:P=o["P"]
    elif moved:
        P=min(P,open_from(created)+LAG)
    H=hday(P,c.get("cut",(15,0)))
    w=o["wd"]-wdb(H,o["H0"]) if H<o["H0"] else o["wd"]
    ex=o["transit"]-1
    if o["F"]:
        if (o["W"] and c.get("failW")) or (not o["W"] and c.get("failO")): w-=ex
    elif ex>0 and c.get("transit"): w-=ex
    return w
