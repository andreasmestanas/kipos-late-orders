# Same as black_week_whatif.py, rerun on the 3 Dec snapshot with the whole sale (23-30 Nov).
import csv
from collections import Counter,defaultdict
from datetime import datetime as D,timedelta,date
from zoneinfo import ZoneInfo
from statistics import median
Z=ZoneInfo('Asia/Nicosia');N='data/snapshot-2026-12-03/';R=lambda p:list(csv.DictReader(open(N+p,encoding='utf-8-sig',newline='')))
L=lambda s:D.fromisoformat(s.replace('Z','+00:00')).astimezone(Z)
bk={p['sku'] for p in R('products.csv') if p['ships_by']!='courier'}
wd=lambda x:x.weekday()<5 and (x.month,x.day) not in((10,1),(10,28))
def add(x,n):
 while n:
  x+=timedelta(1)
  if wd(x):n-=1
 return x
def lag(a,b):
 n=0
 while a<b:
  a+=timedelta(1);n+=wd(a)
 return n
E=defaultdict(dict);allp=Counter();ofd=defaultdict(Counter);hand=defaultdict(Counter);evs=R('events.csv')
for r in sorted(evs,key=lambda r:r['timestamp']):
 if r['resource']=='admin':continue
 a={'Collected':'Handed to courier','Out with driver':'Out for delivery','POD received':'Delivered','Failed attempt':'Delivery failed'}.get(r['activity'],r['activity'])
 if r['activity'] in('Collected','Out with driver','POD received','Failed attempt'):E[r['case_id']]['nic']=1
 E[r['case_id']].setdefault(a,L(r['timestamp']));
print(Counter((r['resource'],r['activity']) for r in evs if r['role']=='Courier'))
O=[]
for r in R('orders.csv'):
 if r['customer_id']=='C00000' or r['status']=='cancelled':continue
 r['d']=L(r['order_date']);r['c']=L(r['created_at']);r['bulk']=any(s in r['items'] for s in bk);r['e']=E[r['order_id']];r['car']='Nic' if 'nic' in r['e'] else 'Akti';O.append(r)
today=date(2026,12,3)
def firstp(c):
 d=c.date()
 return d if wd(d) and c.hour<15 else add(d,1)
due=lambda r:add(r['d'].date(),2)
late=lambda r:L(r['delivered_at']).date()>due(r) if r['status']=='delivered' else today>due(r)
for nm,f in [('Oct',lambda d:d.month==10),('1-18',lambda d:d.month==11 and d.day<=18),('20-22',lambda d:d.month==11 and 20<=d.day<=22),('23-25',lambda d:d.month==11 and 23<=d.day<=25),('23-30',lambda d:d.month==11 and 23<=d.day<=30)]:
 for g in('card','all nonbulky'):
  q=[r for r in O if not r['bulk'] and f(r['d'].date()) and (g!='card' or r['payment_method']=='card')]
  B=[r for r in q if late(r)]
  ms=[r for r in B if r['payment_method']=='card' and (('Handed to courier' not in r['e']) or r['e']['Handed to courier'].date()>firstp(r['c']))]
  # fix courier: handed -> out next workday; late only if that is after due or delivery failed
  def fixc(r):
   h=r['e'].get('Handed to courier')
   if not h:return True
   return not(add(h.date(),1)<=due(r) and 'Delivery failed' not in r['e'])
  afterc=sum(fixc(r) for r in B)
  # fix kipos: first pickup at creation (cards), same observed courier lag; missing out -> stays late
  def fixk(r):
   e=r['e'];h=e.get('Handed to courier');o=e.get('Out for delivery');p=firstp(r['c'])
   if not h or not o or r['status']!='delivered':return True
   return add(p,lag(h.date(),L(r['delivered_at']).date()))>due(r)
  afterk=sum(fixk(r) for r in B)
  fast=sum(max(0,0) for r in B)
  print(nm,g,len(q),'late/overdue',len(B),'card late & missed first pickup',len(ms),'| courier next-day ->',afterc,'| kipos first pickup ->',afterk,'| not handed yet',sum('Handed to courier' not in r['e'] for r in B))
import itertools
print('unshipped card overdue split')
q=[r for r in O if not r['bulk'] and r['payment_method']=='card' and date(2026,11,23)<=r['d'].date()<=date(2026,11,30) and late(r)]
print(Counter(r['status'] for r in q))
# pickup misses: packed after pickup vs packed but left behind
q=[r for r in O if not r['bulk'] and r['payment_method']=='card' and date(2026,11,23)<=r['c'].date()<=date(2026,11,30)]
x=Counter()
for r in q:
 e=r['e'];p=firstp(r['c'])
 h=e.get('Handed to courier')
 if h and h.date()<=p:continue
 k=e.get('Packed')
 x['not packed' if not k else 'packed after pickup' if (k.date()>p or (k.date()==p and k.hour>=15)) else 'packed in time, left behind']+=1
 if not k:x['items '+' ; '.join(i.split(' x')[0] for i in r['items'].split(';'))[:40]]+=1
print(len(q),x)
w=[r for r in O if not r['bulk'] and 'Handed to courier' in r['e']]
for c in('Akti','Nic'):
 s=[r for r in w if r['car']==c and date(2026,11,23)<=r['e']['Handed to courier'].date()<=date(2026,11,30)]
 print(c,len(s),sum('Out for delivery' in r['e'] and lag(r['e']['Handed to courier'].date(),r['e']['Out for delivery'].date())<=1 for r in s),'failed',sum('Delivery failed' in r['e'] for r in s))
