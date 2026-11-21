import csv,re,os,statistics as st
from collections import Counter,defaultdict
from datetime import datetime,timedelta,date,time,timezone
from zoneinfo import ZoneInfo
CY=ZoneInfo("Asia/Nicosia")
HOL={date(2026,10,1),date(2026,10,28)}
R=os.path.dirname(os.path.abspath(__file__))+"/../../../data/snapshot-2026-11-21/"
NOW=datetime(2026,11,21,14,0,tzinfo=CY)
def ts(s): return datetime.fromisoformat(s.replace("Z","+00:00")).astimezone(CY) if s else None
def is_wd(d): return d.weekday()<5 and d not in HOL
def add_wd(d,n):
    while n:
        d+=timedelta(days=1)
        if is_wd(d): n-=1
    return d
def wdb(a,b):
    n=0;d=a
    while d<b:
        d+=timedelta(days=1);n+=is_wd(d)
    return n
def rd(f): return list(csv.DictReader(open(R+f,encoding="utf-8-sig")))
prod={r["sku"]:r for r in rd("products.csv")}
cust={r["id"]:r for r in rd("customers.csv")}
ev=defaultdict(list)
for r in rd("events.csv"):
    r["t"]=ts(r["timestamp"]);ev[r["case_id"]].append(r)
for v in ev.values(): v.sort(key=lambda r:r["t"])
allorders=rd("orders.csv")
orders=[o for o in allorders if o["customer_id"]!="C00000"]
for o in orders:
    for c in("order_date","created_at","delivered_at"): o[c]=ts(o[c])
    o["skus"]=[(m[0],int(m[1]),float(m[2])) for m in re.findall(r"([A-Z]{2}-\d{3}) x(\d+) @([\d.]+)",o["items"])]
    o["bulky"]=any(prod[s]["ships_by"]=="transport company" for s,_,_ in o["skus"])
    o["month"]=o["order_date"].strftime("%Y-%m");o["acct"]=cust[o["customer_id"]]["account_type"]
    o["total"]=float(o["total"]);o["ev"]=ev.get(o["order_id"],[])
    o["entry_h"]=(o["created_at"]-o["order_date"]).total_seconds()/3600
    o["wd"]=wdb(o["order_date"].date(),o["delivered_at"].date()) if o["delivered_at"] else None
    o["late"]=o["wd"]>2 if o["wd"] is not None else None
dl=[o for o in orders if o["delivered_at"]]
def first(o,a):
    for e in o["ev"]:
        if e["activity"]==a: return e["t"]
def pct(a,b): return f"{a}/{b}={a/b:.1%}" if b else f"{a}/0"
