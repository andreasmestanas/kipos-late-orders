# Same as compare_snapshots.py, but 29 Nov vs 3 Dec and the whole sale (23-30 Nov).
import csv
from collections import Counter,defaultdict
from datetime import datetime as D,timedelta,date,timezone
from zoneinfo import ZoneInfo
from statistics import median
Z=ZoneInfo('Asia/Nicosia');R=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig',newline='')))
L=lambda s:D.fromisoformat(s.replace('Z','+00:00')).astimezone(Z)
wd=lambda x:x.weekday()<5 and (x.month,x.day) not in((10,1),(10,28))
def add(x,n):
 while n:
  x+=timedelta(1);n-=wd(x)
 return x
now_={'2026-11-29':D(2026,11,29,17,49,tzinfo=Z),'2026-12-03':D(2026,12,3,14,10,tzinfo=Z)}
for s in now_:
 N=f'data/snapshot-{s}/';pr=R(N+'products.csv');bk={p['sku'] for p in pr if p['ships_by']!='courier'}
 ev=defaultdict(list)
 for r in R(N+'events.csv'):ev[r['case_id']].append((L(r['timestamp']),r['activity'],r['resource'],r['role']))
 O=[r for r in R(N+'orders.csv') if r['customer_id']!='C00000'];now=now_[s];print('=====',s,len(O),Counter(r['status'] for r in O))
 for r in O:
  r['d']=L(r['order_date']).date();r['b']=any(k in r['items'] for k in bk);r['g']='bulky' if r['b'] else r['payment_method'];r['due']=add(r['d'],2)
  r['dl']=r['status']=='delivered';r['late']=r['dl'] and L(r['delivered_at']).date()>r['due'];r['over']=r['status'] in('shipped','packed','processing','pending_payment') and now.date()>r['due']
 print('late total',sum(r['late'] for r in O),'of',sum(r['dl'] for r in O))
 print('stuck >=10 days since out:',len([r for r in O if r['status']=='shipped' and (o:=[t for t,a,*_ in ev[r['order_id']] if a in('Out for delivery','Out with driver')]) and now-max(o)>=timedelta(days=10)]),'value',round(sum(float(r['total']) for r in O if r['status']=='shipped' and (o:=[t for t,a,*_ in ev[r['order_id']] if a in('Out for delivery','Out with driver')]) and now-max(o)>=timedelta(days=10))))
 F=[r for r in O if any(a in('Delivery failed','Failed attempt') for _,a,*_ in ev[r['order_id']])];print('failed orders',len(F),'deliv',sum(r['dl'] for r in F),'late',sum(r['late'] for r in F))
 W=[r for r in O if any(a=='Contact details corrected' for _,a,*_ in ev[r['order_id']])];print('wrong no',len(W),Counter(r['channel'] for r in W),'deliv',sum(r['dl'] for r in W),'late',sum(r['late'] for r in W))
 acc=[(t.hour*60+t.minute) for r in O for t,a,_,ro in ev[r['order_id']] if a=='Payment confirmed' and ro=='Accounts'];print('acc conf',len(acc),'median',divmod(int(median(acc)),60),'before15',sum(x<900 for x in acc))
 print('returned',Counter(r['payment_method'] for r in O if r['status']=='returned'))
 P={'Sep':lambda d:d.month==9,'Oct':lambda d:d.month==10,'Nov1-11':lambda d:d.month==11 and d.day<12,'Nov12-18':lambda d:d.month==11 and 12<=d.day<19,'Nov19-22':lambda d:d.month==11 and 19<=d.day<23,'Nov23-25':lambda d:d.month==11 and 23<=d.day<26,'SALE 23-30Nov':lambda d:d.month==11 and d.day>=23,'Nov26-30':lambda d:d.month==11 and d.day>=26,'Dec':lambda d:d.month==12,'NORMAL 1Sep-18Nov':lambda d:d<date(2026,11,19),'Nov all':lambda d:d.month==11}
 for n,f in P.items():
  q=[r for r in O if f(r['d'])]
  if not q:continue
  dl=sum(r['dl'] for r in q);l=sum(r['late'] for r in q);o=sum(r['over'] for r in q);act=[r for r in q if r['status'] not in('cancelled','returned')]
  wdays=len({r['d'] for r in q if wd(r['d'])})
  print(f"{n}: n{len(q)} per wd {sum(wd(r['d']) for r in q)/wdays:.0f} dl{dl} late{l} {100*l/max(dl,1):.1f}% over{o} late+over {100*(l+o)/max(dl+o,1):.1f}% avg€{sum(float(r['total']) for r in q)/len(q):.1f} canc{100*sum(r['status']=='cancelled' for r in q)/len(q):.1f}%")
  print('    mix',{g:f"{100*sum(r['g']==g for r in q)/len(q):.1f}%" for g in('card','cod','transfer','bulky')},{c:f"{100*sum(r['channel']==c for r in q)/len(q):.0f}%" for c in('web','phone','viber')},'late+over by type',{g:f"{100*sum(r['late'] or r['over'] for r in q if r['g']==g)/max(1,sum(r['dl'] or r['over'] for r in q if r['g']==g)):.1f}% n{sum(r['dl'] or r['over'] for r in q if r['g']==g)}" for g in('card','cod','transfer','bulky')},'deliv only',{g:f"{100*sum(r['late'] for r in q if r['g']==g)/max(1,sum(r['dl'] for r in q if r['g']==g)):.1f}%" for g in('card','cod','transfer','bulky')})
  for ch in('phone','viber'):
   x=[(L(r['created_at'])-L(r['order_date'])).total_seconds()/3600 for r in q if r['channel']==ch];
   if x:print('    entry',ch,round(median(x),1),len(x))
 ch=R(N+'chats.csv');print('chats',len({r['chat_id'] for r in ch}))
