# Same as black_week_stages.py, rerun on the 3 Dec snapshot with the whole sale (23-30 Nov).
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
print('HANDOFF COHORTS non-bulky: lag workdays handoff->out')
def coh(nm,f):
 for c in('Akti','Nic'):
  q=[r for r in O if not r['bulk'] and r['car']==c and 'Handed to courier' in r['e'] and f(r['e']['Handed to courier'].date())]
  if not q:continue
  k=Counter(lag(r['e']['Handed to courier'].date(),r['e']['Out for delivery'].date()) if 'Out for delivery' in r['e'] else 'notyet' for r in q)
  print(nm,c,len(q),'next-day %.0f%%'%(100*k[1]/len(q)),sorted(k.items(),key=str),[ (g,'%.0f%%'%(100*sum('Out for delivery' in r['e'] and lag(r['e']['Handed to courier'].date(),r['e']['Out for delivery'].date())<=1 for r in s)/len(s)),len(s)) for g in('Limassol','Nicosia','Larnaca','Paphos','Famagusta') if (s:=[r for r in q if r['ship_district']==g])])
coh('Oct',lambda d:d.month==10);coh('Nov2-13',lambda d:d.month==11 and 2<=d.day<=13)
for x in(16,17,18,19,20,23,24,25,26,27,30):coh('Nov%d'%x,lambda d:d==date(2026,11,x))
for x in(1,2):coh('Dec%d'%x,lambda d:d==date(2026,12,x))
coh('SALE 23-30',lambda d:date(2026,11,23)<=d<=date(2026,11,30))
print('OUT FOR DELIVERY volumes / in courier queue end of day')
for x in list(range(9,14))+list(range(16,21))+list(range(23,28))+[30,31,32]:
 d=date(2026,11,x) if x<31 else date(2026,12,x-30);o=[]
 for c in('Akti','Nic'):
  q=[r for r in O if not r['bulk'] and r['car']==c]
  o+= [c,'in',sum(r['e'].get('Handed to courier',D(1990,1,1)).date()==d for r in q),'out',sum(r['e'].get('Out for delivery',D(1990,1,1)).date()==d for r in q),'waiting',sum('Handed to courier' in r['e'] and d-timedelta(14)<=r['e']['Handed to courier'].date()<=d and not('Out for delivery' in r['e'] and r['e']['Out for delivery'].date()<=d) for r in q)]
 print(d,*o)
print('PACKING+PICKUP: card/cod nonbulky; picked up by first pickup after creation?')
def firstp(c):
 d=c.date()
 if not(wd(d) and c.hour<15):d=add(d,1)
 return d
def due(r):return add(r['d'].date(),2)
per=[('Oct',lambda d:d.month==10),('1-11',lambda d:d.month==11 and d.day<12),('12-18',lambda d:d.month==11 and 12<=d.day<19)]+[('Nov %d'%x,lambda d,x=x:d==date(2026,11,x)) for x in(19,20,21,22,23,24,25,26)]+[('19-22',lambda d:d.month==11 and 19<=d.day<=22),('23-25',lambda d:d.month==11 and 23<=d.day<=25),('23-30',lambda d:d.month==11 and 23<=d.day<=30)]
for nm,f in per:
 q=[r for r in O if r['payment_method'] in('card',) and not r['bulk'] and f(r['d'].date())]
 m=0;np=0;bad=Counter();bynic=Counter()
 for r in q:
  e=r['e'];h=e.get('Handed to courier');hd=h.date() if h else today
  m+=hd>firstp(r['c']) 
  dl=r['status']=='delivered';L_=(L(r['delivered_at']).date()>due(r)) if dl else (today>due(r))
  bynic[r['car'],L_]+=1
  if not L_:continue
  # slow first leg / handoff too late for next day out to be in time
  o=e.get('Out for delivery');ontime=add(hd,1)<=due(r)
  if not ontime and hd>firstp(r['c']):bad['kipos: missed first pickup']+=1
  elif not ontime:bad['ordered/entered too late for pickup']+=1
  elif (not o) or o.date()>due(r):bad['courier: not out by due day']+=1
  elif 'Delivery failed' in e:bad['failed delivery']+=1
  else:bad['other courier']+=1
 print(nm,'n',len(q),'missed first pickup',m,'%.0f%%'%(100*m/max(1,len(q))),'late/overdue',sum(bad.values()),dict(bad),dict(bynic))
print('same-day: hours created->packed med; Oct vs 23-27 for orders created wd 8-12; %packed before 15')
for nm,f in per[:3]+[('23-27',lambda d:d.month==11 and 23<=d.day<=27)]:
 q=[r for r in O if r['payment_method']=='card' and not r['bulk'] and f(r['c'].date()) and wd(r['c'].date()) and r['c'].hour<13 and 'Packed' in r['e']]
 print(nm,len(q),'packed before 15 same day %.0f%%'%(100*sum(r['e']['Packed'].date()==r['c'].date() and r['e']['Packed'].hour<15 for r in q)/max(1,len(q))))
print('did not-late counterfactual: 23-25 card/cod handed by first pickup')
print('failed rate by period',[(nm,sum('Delivery failed' in r['e'] for r in q),len(q)) for nm,f in per[:3]+per[-1:] for q in[[r for r in O if 'Out for delivery' in r['e'] and f(r['d'].date())]]])
for nm,g in(('Akti',('Nicosia',)),):pass
m=[(k,v) for k,v in Counter((r['car'],r['ship_district'],r['e']['Handed to courier'].date()>=date(2026,11,18)) for r in O if 'Handed to courier' in r['e']).items() if k[1]=='Nicosia'];print(m)
print('split among orders w multi packing: affected late?')
