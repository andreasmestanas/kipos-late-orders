import sys;sys.path.insert(0,'.')
from optlib import *
from itertools import product
COVER={(13,0):.94,(14,0):.75}
CH={(13,0):.897,(14,0):.897,(14,30):.949}
def wrap(pf):
    def g(o,T):
        if T<=o["order_date"]:return 0.
        return pf(o,T)
    return g
models={"low(bank-hours)":wrap(pB),"central(chat)":wrap(lambda o,T:CH[(T.hour,T.minute)]),"high(lognormal)":wrap(pA)}
LN=("Limassol","Nicosia")
def ev_(o,pf,chk=None,cut=(15,0),bulky=0,rb=0,en=0,van=0,link=0,retail=False,remote=0):
    if not o["late"]:return 0.
    if remote and o["ship_town"] in("Tsada","Polis Chrysochous","Kathikas") and o["wd"]<=3:return 1.
    tot=0.
    W=[(1,rb),(0,1-rb)] if o.get("W") and rb else [(0,1.)]
    E_=[(1,en),(0,1-en)] if o["channel"] in("phone","viber") and en else [(0,1.)]
    for (w,a),(e,b) in product(W,E_):
        c={"cut":cut}
        if bulky:c["bulky"]=1
        if w:c["failW"]=1
        if e:c["entry"]=1
        if van and o["ship_district"] in LN and not o["bulky"]:c["cut"]=(17,0);c["transit"]=1
        base=cf(o,c)<=2;val=base
        if o["payment_method"]=="transfer" and not o["bulky"] and o["conf"]:
            if chk:
                T=at(o["conf"].date(),*chk);p=(pf(o,T) if T<o["conf"] else 0)*COVER[chk]
                x=dict(c);x["paytime"]={o["order_id"]:T};val=p*(cf(o,x)<=2)+(1-p)*base
            if link and (not retail or o["acct"]=="retail"):
                T=at(o["conf"].date(),14,30);p=pf(o,T) if T<o["conf"] else 0
                x=dict(c);x["paytime"]={o["order_id"]:T};v=p*(cf(o,x)<=2)+(1-p)*base
                val=link*max(val,v)+(1-link)*val
        tot+=a*b*val
    return tot
A={"13:00 bank check":dict(chk=(13,0)),"14:00 bank check":dict(chk=(14,0)),"17:00 pickup":dict(cut=(17,0)),"17:00 pickup (packed by 16:45)":dict(cut=(16,45)),
"Card link all, 50%":dict(link=.5),"Card link retail, 50%":dict(link=.5,retail=True),"Bulky honest promise":dict(bulky=1),
"Read-back (70%)":dict(rb=.7),"Web form/entry (50%)":dict(en=.5),"Van L+N":dict(van=1),
"CORE=13:00+bulky+readback+form":dict(chk=(13,0),bulky=1,rb=.7,en=.5),
"CORE excl bulky":dict(chk=(13,0),rb=.7,en=.5),
"CORE+17:00":dict(chk=(13,0),bulky=1,rb=.7,en=.5,cut=(17,0)),
"CORE+17:00 (16:45)":dict(chk=(13,0),bulky=1,rb=.7,en=.5,cut=(16,45)),
"CORE+retail link 50%":dict(chk=(13,0),bulky=1,rb=.7,en=.5,link=.5,retail=True),
"CORE+remote promise":dict(chk=(13,0),bulky=1,rb=.7,en=.5,remote=1),
"CORE+van":dict(chk=(13,0),bulky=1,rb=.7,en=.5,van=1),
"CORE+17:00+van":dict(chk=(13,0),bulky=1,rb=.7,en=.5,cut=(17,0),van=1)}
for mth in("2026-10","2026-09"):
    R=[o for o in dl if o["month"]==mth];n=sum(o["late"] for o in R);print(f"\n{mth}: late {n}/{len(R)}={n/len(R):.1%}")
    for k,a in A.items():
        v=[sum(ev_(o,p,**a) for o in R) for p in models.values()]
        print(f" {k:<36}{v[0]:6.0f}{v[1]:6.0f}{v[2]:6.0f}   late% after (central) {100*(n-v[1])/len(R):.1f}")
