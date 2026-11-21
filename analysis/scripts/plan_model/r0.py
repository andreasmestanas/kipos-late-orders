import sys;sys.path.insert(0,'.')
from engine import *
E_="Eleni Charalambous"
x=[e for v in ev.values() for e in v if e["resource"]==E_]
print("Eleni events",Counter(e["activity"] for e in x))
m=sorted(e["t"].hour*60+e["t"].minute for e in x);print("clock min/p1/med/p99/max",[f"{q//60}:{q%60:02d}" for q in(m[0],m[len(m)//100],m[len(m)//2],m[len(m)*99//100],m[-1])])
print("hours",sorted(Counter(e["t"].hour for e in x).items()))
c=[ts(r["sent_at"]) for r in rd("chats.csv") if r["sender"]==E_]
print("Eleni chat msgs",len(c),sorted(Counter(t.hour for t in c).items()))
print("all chat staff",Counter(r["sender"] for r in rd("chats.csv") if r["sender"]!="customer").most_common(8))
d=defaultdict(list)
for e in x:
    if e["activity"]=="Payment confirmed":d[e["t"].date()].append(e["t"])
f=[min(v) for v in d.values()];l=[max(v) for v in d.values()]
q=lambda a:[f"{z//60}:{z%60:02d}" for z in (lambda s:(s[0],s[len(s)//2],s[-1]))(sorted(t.hour*60+t.minute for t in a))]
print("first confirm of day min/med/max",q(f),"last",q(l),"span min med",st.median((b-a).total_seconds()/60 for a,b in zip(f,l)),"days",len(d))
T=[o for o in dl if o["payment_method"]=="transfer" and not o["bulky"]]
print("delivered courier transfers",len(T))
A=[o for o in orders if o["payment_method"]=="transfer" and not o["bulky"] and first(o,"Payment confirmed") and first(o,"Packed")]
s=[o for o in A if first(o,"Packed").date()==first(o,"Payment confirmed").date()]
print("courier-item transfers",len(A),"packed same day",len(s),"strictly before 17:00",sum(first(o,"Packed")<at(first(o,"Packed").date(),17) for o in s),"by 16:45",sum(first(o,"Packed")<=at(first(o,"Packed").date(),16,45) for o in s))
g=[(first(o,"Packed")-first(o,"Payment confirmed")).total_seconds()/60 for o in s];g.sort();print("same-day confirm->packed min p50/p75/p90",g[len(g)//2],g[len(g)*3//4],g[len(g)*9//10])
