import sys;sys.path.insert(0,'.')
from base import *
from engine import at
A=[o for o in orders if o["payment_method"]=="transfer" and not o["bulky"] and first(o,"Payment confirmed") and first(o,"Packed")]
H=[o for o in A if first(o,"Handed to courier")]
s=lambda x:sum(first(o,"Packed").date()==first(o,"Payment confirmed").date() and first(o,"Packed")<at(first(o,"Packed").date(),17,0) if False else first(o,"Packed").date()==first(o,"Payment confirmed").date() and first(o,"Packed").hour<17 for o in x)
print("all",len(A),s(A),"| with Akti handover",len(H),s(H),"| handed same day",sum(first(o,"Handed to courier").date()==first(o,"Payment confirmed").date() for o in H))
