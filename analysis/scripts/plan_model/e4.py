import sys;sys.path.insert(0,'.')
from base import *
def hand(o): return first(o,"Handed to courier") or first(o,"Collected") or first(o,"Handed to transport company")
def m(t):return t.hour*60+t.minute
B=[o for o in orders if first(o,"Packed")]
# Transfer: confirm minute vs same-day pack
T=[o for o in B if o["payment_method"]=="transfer" and first(o,"Payment confirmed")]
tab=defaultdict(Counter)
for o in T:
    c=first(o,"Payment confirmed");tab[m(c)//10*10][first(o,"Packed").date()==c.date()]+=1
print("confirm 10min bucket -> packed same day F/T")
for k in sorted(tab):print(f"{k//60}:{k%60:02d}",tab[k][False],tab[k][True])
# which same-day? order placed same day as confirm?
tab=Counter()
for o in T:
    c=first(o,"Payment confirmed");tab[(c.date()==o["order_date"].date(),first(o,"Packed").date()==c.date())]+=1
print("(ordered same day as confirm, packed same day)",tab)
print("by weekday/conf",Counter((first(o,'Payment confirmed').strftime('%a'),first(o,"Packed").date()==first(o,'Payment confirmed').date()) for o in T))
sd=[o for o in T if first(o,"Packed").date()==first(o,"Payment confirmed").date()]
print("same-day packed minutes after confirm", st.median((first(o,"Packed")-first(o,"Payment confirmed")).total_seconds()/60 for o in sd), "latest",max(first(o,"Packed").strftime("%H:%M") for o in sd), sum(m(first(o,"Packed"))<=16*60+45 for o in sd),len(sd))
print("packed time quantiles sd",[f"{(lambda x:x//60)(q)}:{q%60:02d}" for q in [sorted(m(first(o,'Packed')) for o in sd)[int(len(sd)*p)] for p in(.1,.25,.5,.75,.9,.99)]])
nxt=[o for o in T if first(o,"Packed").date()!=first(o,"Payment confirmed").date()]
print("next-day picked hour",sorted(Counter(first(o,"Picked").hour for o in nxt).items()))
print("next-day: gap days",Counter(wdb(first(o,"Payment confirmed").date(),first(o,"Packed").date()) for o in nxt))
# what differs same-day vs next: order time of day, day
for lab,s in(("same",sd),("next",nxt)):
    print(lab,len(s),"order hr med",st.median(o["order_date"].hour for o in s),"conf med",st.median(m(first(o,"Payment confirmed")) for o in s),"acct",Counter(o["acct"] for o in s),"ch",Counter(o["channel"] for o in s),"bulky",sum(o["bulky"] for o in s))
print("order-same-day vs conf:")
print(Counter((o["order_date"].date()==first(o,"Payment confirmed").date(), o in sd) for o in T))
# conf day queue: how many transfers are confirmed per day; sequence order within day: are later ones missed?
byd=defaultdict(list)
for o in T: byd[first(o,"Payment confirmed").date()].append(o)
print("day conf n vs share same-day",sorted((len(v),sum(first(o,"Packed").date()==d for o in v)) for d,v in byd.items())[:6],"...")
# card cutoff
N=[o for o in B if o["payment_method"]!="transfer" and not o["bulky"] and is_wd(o["created_at"].date())]
tab=defaultdict(Counter)
for o in N:
    if 12*60<=m(o["created_at"])<16*60:
        tab[m(o["created_at"])//10*10][first(o,"Packed").date()==o["created_at"].date()]+=1
print("created bucket -> packed same day F/T (nontransfer)")
for k in sorted(tab):print(f"{k//60}:{k%60:02d}",tab[k][False],tab[k][True])
tab=defaultdict(Counter)
H=[o for o in N if hand(o)]
for o in H:
    if 13*60<=m(o["created_at"])<16*60: tab[m(o["created_at"])//10*10][hand(o).date()==o["created_at"].date()]+=1
print("created bucket -> handed same day F/T")
for k in sorted(tab):print(f"{k//60}:{k%60:02d}",tab[k][False],tab[k][True])
pk=[(m(first(o,"Picked")),first(o,"Packed")) for o in N if first(o,"Packed").date()!=o["created_at"].date()]
print("packed NEXT day: created hr",sorted(Counter(o["created_at"].hour for o in N if first(o,"Packed").date()!=o["created_at"].date()).items()))
print("packed after 15:00 same day, nontransfer",sum(first(o,"Packed").date()==o["created_at"].date() and first(o,"Packed").hour>=15 for o in N))
pa=[m(first(o,"Packed")) for o in N if first(o,"Packed").date()==o["created_at"].date() and first(o,"Packed").hour>=15]
print("  of which <=16:59",sum(x<17*60 for x in pa), "max",max(pa)//60,max(pa)%60)
