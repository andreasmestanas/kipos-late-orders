"""Builds the summary tables for the v2 dashboard from the 3 Dec 2026 snapshot.

Run from the project folder:  python3 -B -I submission/build_dashboard_v2_data.py
Writes JSON files ({rows, meta}) to submission/dashboard_data_v2/. Counts and totals only:
no names, phones, emails or order numbers. Cost-benefit figures are copied from
analysis/cost_benefit.md (21 Nov model, normal weeks); they rest on Sep and Oct, which did not change.
"""
import csv, json, os, pathlib
from collections import defaultdict
from datetime import datetime as D, timedelta, date
from zoneinfo import ZoneInfo

SNAP = 'data/snapshot-2026-12-03/'
NOW = D(2026, 12, 3, 14, 10, tzinfo=ZoneInfo('Asia/Nicosia'))
OUT = pathlib.Path('submission/dashboard_data_v2'); OUT.mkdir(exist_ok=True)
CODE = pathlib.Path(__file__).read_text()
Z = ZoneInfo('Asia/Nicosia')
R = lambda p: list(csv.DictReader(open(SNAP + p, encoding='utf-8-sig', newline='')))
L = lambda s: D.fromisoformat(s.replace('Z', '+00:00')).astimezone(Z)
wd = lambda x: x.weekday() < 5 and (x.month, x.day) not in ((10, 1), (10, 28))
def add(x, n):
    while n:
        x += timedelta(1); n -= wd(x)
    return x
def lag(a, b):
    n = 0
    while a < b:
        a += timedelta(1); n += wd(a)
    return n

def save(name, rows, source):
    meta = [{'label': 'Built by', 'value': CODE, 'type': 'code', 'lang': 'python'},
            {'label': 'Input', 'value': source}]
    json.dump({'rows': rows, 'meta': meta}, open(OUT / f'{name}.json', 'w'), ensure_ascii=False, indent=0)

SNAPNOTE = 'Kipos Home API snapshot, 3 Dec 2026 14:10 Cyprus time (data/snapshot-2026-12-03)'
CBA = 'analysis/cost_benefit.md (21 Nov 2026 model; normal weeks, Sep and Oct data, unchanged on 3 Dec)'

bulky = {p['sku'] for p in R('products.csv') if p['ships_by'] != 'courier'}
ev = defaultdict(list)
for r in R('events.csv'):
    ev[r['case_id']].append((L(r['timestamp']), r['activity'], r['resource']))
O = [r for r in R('orders.csv') if r['customer_id'] != 'C00000']
for r in O:
    r['d'] = L(r['order_date']).date(); r['due'] = add(r['d'], 2)
    r['g'] = 'Big item' if any(k in r['items'] for k in bulky) else {'card': 'Card', 'cod': 'Cash on delivery', 'transfer': 'Bank transfer'}[r['payment_method']]
    r['dl'] = r['status'] == 'delivered'
    r['late'] = r['dl'] and L(r['delivered_at']).date() > r['due']
    r['over'] = r['status'] in ('shipped', 'packed', 'processing', 'pending_payment') and NOW.date() > r['due']
    r['counted'] = r['dl'] or r['over']

def stats(q):
    dl = sum(r['dl'] for r in q); late = sum(r['late'] for r in q); over = sum(r['over'] for r in q)
    days = len({r['d'] for r in q if wd(r['d'])})
    return dict(orders=len(q), per_working_day=round(sum(wd(r['d']) for r in q) / max(days, 1)),
                delivered=dl, late=late, overdue=over,
                late_pct=round(100 * late / max(dl, 1), 1),
                late_or_overdue_pct=round(100 * (late + over) / max(dl + over, 1), 1),
                avg_order=round(sum(float(r['total']) for r in q) / max(len(q), 1), 1))

# 1. periods
P = [('2026-09', 'September', 'Normal', lambda d: d.month == 9, 11.5),
     ('2026-10', 'October', 'Normal', lambda d: d.month == 10, 14.4),
     ('2026-11a', '1–11 Nov', 'Normal', lambda d: d.month == 11 and d.day <= 11, None),
     ('2026-11b', '12–18 Nov', 'Normal', lambda d: d.month == 11 and 12 <= d.day <= 18, None),
     ('2026-11c', '19–22 Nov', 'Before sale, delivered in it', lambda d: d.month == 11 and 19 <= d.day <= 22, None),
     ('2026-11d', 'Sale 23–30 Nov', 'Sale', lambda d: d.month == 11 and d.day >= 23, None),
     ('normal', 'All normal weeks (1 Sep–18 Nov)', 'Normal', lambda d: d < date(2026, 11, 19), None)]
periods = []
for key, label, kind, f, fix in P:
    s = stats([r for r in O if f(r['d'])]); s.update(key=key, period=label, kind=kind, with_stage1_pct=fix)
    periods.append(s)
save('periods', periods, SNAPNOTE + '. Late = delivered after the end of the 2nd working day after the order date. with_stage1_pct is from the 21 Nov plan model.')

# 2. weekly (order week, Monday), up to the week of 23 Nov (all due)
wk = defaultdict(list)
for r in O:
    if r['d'] <= date(2026, 11, 29):
        wk[r['d'] - timedelta(r['d'].weekday())].append(r)
weekly = []
for w in sorted(wk):
    q = wk[w]; c = sum(r['counted'] for r in q); lo = sum(r['late'] or r['over'] for r in q)
    weekly.append(dict(week=w.isoformat(), orders=len(q), counted=c, late_or_overdue=lo,
                       late_or_overdue_pct=round(100 * lo / max(c, 1), 1), sale='yes' if w >= date(2026, 11, 23) else 'no'))
save('weekly', weekly, SNAPNOTE + '. Orders grouped by the Monday of the order week. Overdue = still open after the due date.')

# 3. order types, normal vs sale
groups = []
for g in ('Card', 'Cash on delivery', 'Bank transfer', 'Big item'):
    row = {'group': g}
    for k, f in (('normal', lambda d: d < date(2026, 11, 19)), ('sale', lambda d: date(2026, 11, 23) <= d <= date(2026, 11, 30))):
        q = [r for r in O if f(r['d']) and r['g'] == g and r['counted']]
        row[k + '_n'] = len(q); row[k + '_pct'] = round(100 * sum(r['late'] or r['over'] for r in q) / max(len(q), 1), 1)
    groups.append(row)
save('groups', groups, SNAPNOTE + '. Late or overdue share by order type. Big item = any of the 9 products sent by transport company.')

# 4. courier next-day share and backlog
E = {}
for k, v in ev.items():
    e = {}
    for t, a, res in sorted(v):
        if res == 'admin': continue
        a2 = {'Collected': 'Handed to courier', 'Out with driver': 'Out for delivery', 'POD received': 'Delivered', 'Failed attempt': 'Delivery failed'}.get(a, a)
        if a in ('Collected', 'Out with driver', 'POD received', 'Failed attempt'): e['nic'] = 1
        e.setdefault(a2, t)
    E[k] = e
nb = [r for r in O if r['g'] != 'Big item' and r['status'] != 'cancelled' and 'Handed to courier' in E.get(r['order_id'], {})]
for r in nb:
    r['e'] = E[r['order_id']]; r['car'] = 'Nicosia Rapid' if 'nic' in r['e'] else 'Akti'
courier = []
for label, f in (('October', lambda d: d.month == 10), ('2–13 Nov', lambda d: d.month == 11 and 2 <= d.day <= 13),
                 ('16–20 Nov', lambda d: d.month == 11 and 16 <= d.day <= 20), ('Sale 23–30 Nov', lambda d: d.month == 11 and d.day >= 23),
                 ('1 Dec', lambda d: d == date(2026, 12, 1))):
    for c in ('Akti', 'Nicosia Rapid'):
        q = [r for r in nb if r['car'] == c and f(r['e']['Handed to courier'].date())]
        if not q: continue
        nd = sum('Out for delivery' in r['e'] and lag(r['e']['Handed to courier'].date(), r['e']['Out for delivery'].date()) <= 1 for r in q)
        courier.append(dict(key=f'{label}|{c}', pickup=label, courier=c, parcels=len(q), next_day=nd, next_day_pct=round(100 * nd / len(q))))
save('courier', courier, SNAPNOTE + '. Parcels (no big items) that went out for delivery on the working day after the courier collected them. 1 Dec is still partial.')

backlog = []
days = [date(2026, 11, d) for d in (9, 10, 11, 12, 13, 16, 17, 18, 19, 20, 23, 24, 25, 26, 27, 30)] + [date(2026, 12, 1), date(2026, 12, 2)]
ak = [r for r in nb if r['car'] == 'Akti']
for d in days:
    inn = sum(r['e']['Handed to courier'].date() == d for r in ak)
    wait = sum(d - timedelta(14) <= r['e']['Handed to courier'].date() <= d and not ('Out for delivery' in r['e'] and r['e']['Out for delivery'].date() <= d) for r in ak)
    backlog.append(dict(day=d.isoformat(), collected=inn, waiting=wait, extra_pile=wait - inn))
save('backlog', backlog, SNAPNOTE + '. Akti parcels waiting at the end of each working day, minus that day\'s own pickups (the extra pile).')

# 5. split orders
sp = [k for k, v in ev.items() if sum(a == 'Packed' for _, a, _ in v) > 1]
spo = [r for r in O if r['order_id'] in sp]
by_last = 0
for r in spo:
    d = sorted(t for t, a, _ in ev[r['order_id']] if a in ('Delivered', 'POD received'))
    by_last += (d[-1].date() > r['due']) if len(d) > 1 else NOW.date() > r['due']

# 6. key facts (from data)
acc = sorted(t.hour * 60 + t.minute for r in O for t, a, res in ev[r['order_id']] if a == 'Payment confirmed' and res != 'admin' and any(x[1] == 'Payment confirmed' for x in ev[r['order_id']]) and r['payment_method'] == 'transfer')
sale = next(p for p in periods if p['key'] == '2026-11d'); normal = next(p for p in periods if p['key'] == 'normal')
facts = [
    dict(key='orders_total', label='Orders in the data (1 Sep–2 Dec)', value=len(O)),
    dict(key='sale_orders', label='Orders placed in the sale', value=sale['orders']),
    dict(key='sale_late_or_overdue', label='Sale orders late or overdue', value=sale['late'] + sale['overdue']),
    dict(key='split_orders', label='Orders sent as two boxes (all in the sale)', value=len(spo)),
    dict(key='split_late_first_box', label='Split orders late, judged by first box', value=sum(r['late'] for r in spo)),
    dict(key='split_late_last_box', label='Split orders late, judged by last box', value=by_last),
    dict(key='transfers_before_15', label='Transfers confirmed before 15:00', value=sum(x < 900 for x in acc)),
    dict(key='transfers_confirmed', label='Transfers confirmed by accounts', value=len(acc)),
]
save('facts', facts, SNAPNOTE)

# 7. cost-benefit (copied from the 21 Nov model)
options = [
    dict(option='14:00 bank check', avoided=59, cost_month=0, cash_saved=0, pays_back='Nothing needed', verdict='Do now', note='If it fits Eleni\'s existing hours (assumption)'),
    dict(option='Phone number read-back', avoided=6, cost_month=20, cash_saved=27.3, pays_back='Nothing needed', verdict='Do now', note='Saves repeat deliveries'),
    dict(option='Honest big-item delivery time', avoided=0, cost_month=7.5, cash_saved=0, pays_back='Not a speed-up', verdict='Do now', note='€90 once, over 12 months. Makes the promise true'),
    dict(option='Retail card link', avoided=5, cost_month=29, cash_saved=0, pays_back='1 kept order per 2.7 late avoided', verdict='Backup', note='About 22 on its own; use if 14:00 is impossible'),
    dict(option='Phone and Viber order form', avoided=5, cost_month=37.5, cash_saved=0, pays_back='1 in 2', verdict='Wait', note='€450 once, year 1'),
    dict(option='17:00 courier pickup', avoided=23, cost_month=180, cash_saved=0, pays_back='1 in 2', verdict='Wait', note='Only feeds a full courier in a sale'),
    dict(option='Delivery van', avoided=50, cost_month=2550, cash_saved=0, pays_back='567 parcels a month', verdict='Wait', note='Less €4.50 per parcel carried; needs a route test'),
]
save('options', options, CBA)
packages = [
    dict(package='Stage 1, no extra pay', avoided=65, cost=27.5, cash_saved=27.3, net_0=0, net_0055=56, net_0117=119, net_025=256),
    dict(package='Stage 1, €100 extra pay', avoided=65, cost=127.5, cash_saved=27.3, net_0=-100, net_0055=-44, net_0117=19, net_025=156),
    dict(package='Full plan, no extra pay', avoided=74, cost=94, cash_saved=27.3, net_0=-67, net_0055=-2, net_0117=71, net_025=227),
    dict(package='Full plan + 17:00, no extra pay', avoided=97, cost=274, cash_saved=27.3, net_0=-247, net_0055=-162, net_0117=-67, net_025=137),
]
save('packages', packages, CBA + '. Monthly net, valuing a kept order at €15.80, at 0, 0.055 (best estimate), 0.117 and 0.25 future orders lost per late order.')
van = [dict(parcels=375, per_day=19, net_fee_only=-862, net_with_cod=-610),
       dict(parcels=567, per_day=28, net_fee_only=0, net_with_cod=383),
       dict(parcels=750, per_day=38, net_fee_only=825, net_with_cod=1330)]
save('van', van, CBA + '. Van costs €2,550 a month (driver €1,800, lease €450, fuel €300) and saves €4.50 per parcel carried.')
money = [
    dict(key='cost_per_late', label='Cost of one late order', value=1.74, low=0.87, high=2.72),
    dict(key='do_nothing_month', label='Changing nothing, per month', value=371, low=None, high=None),
    dict(key='do_nothing_year', label='Changing nothing, per year', value=4460, low=2230, high=6970),
    dict(key='stage1_year1', label='Stage 1 gain, year 1', value=924, low=248, high=1686),
    dict(key='stage1_year2', label='Stage 1 gain, each year from year 2', value=1014, low=None, high=None),
    dict(key='stage1_avoided', label='Late orders Stage 1 prevents a month', value=65, low=47, high=85),
]
save('money', money, CBA + ' and HANDOFF (cost of late orders: repeat deliveries, staff time, lost future profit).')
year1 = [dict(item='Repeat deliveries saved', value=328), dict(item='Staff time saved', value=250),
         dict(item='Sales kept', value=676), dict(item='Cost of the changes', value=-330)]
save('year1', year1, CBA + '. Stage 1, year 1, no extra pay.')
causes = [dict(cause=c, share_pct=s, low=lo, high=hi) for c, s, lo, hi in (
    ('Bank transfer wait', 42.1, 36.5, 47.4), ('Slow courier trip', 15.6, 11.4, 19.7), ('Missed 15:00 pickup', 13.1, 10.4, 15.7),
    ('Big items', 12.6, 8.8, 16.7), ('Other failed delivery', 8.2, 5.1, 11.9), ('Slow phone or Viber entry', 4.5, 2.8, 6.2), ('Wrong phone number', 4.0, 2.0, 6.6))]
save('causes', causes, 'analysis/second_analysis_findings.md (October late orders, each shared fairly between its causes). October did not change on 3 Dec.')
whatif = [dict(scenario='As it happened', still_late=309), dict(scenario='Kipos never misses the first pickup', still_late=253),
          dict(scenario='Courier out next day, no failed deliveries', still_late=42)]
save('whatif', whatif, 'analysis/scripts/black_week_whatif_3dec.py on the 3 Dec snapshot. 729 card orders placed 23–30 Nov (no big items). The two fixes overlap.')
addon = [dict(step='Shop collection for Limassol customers', detail='1 in 5 of Akti\'s 340 Limassol sale parcels = 68 fewer (about 11 a working day)', saving=306),
         dict(step='Warn both couriers before a sale', detail='No benefit counted', saving=0),
         dict(step='Longer promise in a sale and the week after', detail='Makes the promise honest; prevents no delay', saving=0),
         dict(step='Check stock of sale products beforehand', detail='25 orders were split into two boxes', saving=0)]
save('addon', addon, 'analysis/comparison_29nov_vs_3dec.md. Uptake (1 in 5) is an assumption; €4.50 courier fee per parcel from Eleni\'s note.')
print('written', sorted(p.name for p in OUT.iterdir()))
print('periods', [(p['period'], p['late_pct'], p['late_or_overdue_pct']) for p in periods])
print('facts', facts)
print('weekly', [(w['week'], w['late_or_overdue_pct']) for w in weekly])
