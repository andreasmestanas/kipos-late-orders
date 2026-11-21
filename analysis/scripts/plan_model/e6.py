import sys;sys.path.insert(0,'.')
from engine import *
chats=rd("chats.csv")
kw=re.compile(r"(πλήρωσ|πληρωσ|κατάθεσ|καταθεσ|έμβασμα|εμβασμα|μεταφορά|μεταφορα|transfer|proof|απόδειξη|αποδειξη|bank|τράπεζα|τραπεζα)",re.I)
txt=defaultdict(list)
for r in chats: txt[r["chat_id"]].append(r)
hits=[k for k,v in txt.items() if any(m["sender"]=="customer" and kw.search(m["text"]) for m in v)]
print("chats mentioning payment:",len(hits),"of",len(txt))
pat=re.compile(r"(\b\d{1,2}[:.]\d{2}\b|σήμερα το πρω|το πρωί|this morning|χθες|yesterday|sent|έστειλα|εστειλα|έκανα|εκανα)",re.I)
n=0
for k in hits:
    for m in txt[k]:
        if m["sender"]=="customer" and kw.search(m["text"]) and pat.search(m["text"]):
            n+=1
            if n<=30: print(k,m["sent_at"][5:16],re.sub(r"\d{6,}","#",m["text"])[:150].replace("\n"," "))
print("matches",n)
print("---staff mention times")
sp=re.compile(r"(16[:.]00|4 το απόγευμα|τέσσερις|16:|four|afternoon|απόγευμα)",re.I)
c=Counter()
for k,v in txt.items():
    for m in v:
        if m["sender"]!="customer" and kw.search(m["text"]) and sp.search(m["text"]): c[k]+=1
print("chats where staff mention check time",len(c))
for k in list(c)[:5]:
    for m in txt[k]:
        if m["sender"]!="customer" and sp.search(m["text"]): print(k,m["text"][:170].replace("\n"," "));break
