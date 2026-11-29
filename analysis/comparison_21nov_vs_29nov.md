# Old data (21 Nov) compared with new data (29 Nov 2026)

Old = `data/snapshot-2026-11-21/`, used for the v1 PDF. New = `data/snapshot-2026-11-29/`, taken 29 Nov about 17:50 Cyprus time.
The same lateness rule is used on both. Test customer C00000 is excluded, except in the raw counts of Table 1.
**The new data is provisional:** the sale runs until 30 Nov and many orders are still open. "Overdue" = still open after the due date; some older ones may only lack a delivery record.

## 1. Size of the data (raw counts)
| | Old | New | Change |
|---|---:|---:|---:|
| Orders | 3,375 | 4,335 | +960 |
| Customers | 2,590 | 3,380 | +790 |
| Products | 85 | 85 | 0 |
| Chats | 1,101 | 1,282 | +181 |
| Event log lines | 23,299 | 28,897 | +5,598 |
| Call recordings (a sample) | 281 | 327 | +46 |

## 2. Figures from v1
| | Old | New | Why |
|---|---:|---:|---|
| September late (delivered) | 17.4% | 17.4% | Same orders |
| October late (delivered) | 19.9% | 19.9% | Same orders |
| 1-11 Nov late (delivered) | 25.0% | 25.0% | Same orders |
| 12-18 Nov late (delivered) | 16.6% | 23.0% | Open late orders have since arrived |
| November so far (delivered) | 21.4% | 28.7% | Sale added; don't use as one figure |
| Orders delivered | 3,084 | 3,629 | More time |
| Late orders | 598 | 813 | More orders, and the sale |
| Late share, all delivered | 19.4% | 22.4% | The sale |
| Orders with a failed delivery | 164 | 185 | More orders |
| Wrong phone numbers fixed | 33 | 36 | All still phone or Viber |
| Stuck orders (10+ days after last going out) | 57 (€4,204) | 63 (€4,701) | More orders passed 10 days |
| Transfers confirmed by accounts | 612 | 706 | More time |
| Median confirmation time | 16:19 | 16:19 | No change |
| Confirmed before 15:00 | 0 | 0 | No change |
| Bank transfer's share of late orders (main-cause method, all delivered) | 58.0% | 49.8% | Sale added other late orders |
| Orders sent as two boxes | 0 | 14 | Possible stock shortages; one call mentions stock |

## 3. Normal weeks compared with the sale (both from the new data)
Orders placed 1 Sep-18 Nov (normal) and 23-25 Nov (sale, the only sale days already due).

| | Normal | Sale |
|---|---:|---:|
| Orders | 3,250 | 531 |
| Orders per working day | 52 | 177 |
| Average order | €61.2 | €45.8 |
| Card | 56.8% | 62.7% |
| Cash on delivery | 21.4% | 20.7% |
| Bank transfer | 19.2% | 10.9% |
| Big items | 2.6% | 5.6% |
| Late, delivered only | 20.1% | 34.8% |
| **Late or overdue** | **21.7%** | **49.9%** |
| Card: late or overdue | 7.0% | 41.0% |
| Cash on delivery: late or overdue | 15.2% | 48.6% |
| Bank transfer: late or overdue | 63.9% | 78.9% |
| Big items: late or overdue | 98.8% | 100% |

Small sale groups: transfer 57 orders due or delivered, big items 28.
Orders placed 19-22 Nov were before the sale but mostly delivered during it: 40.8% late (53 of 130). Kept out of both columns.

## 4. Courier: went out the working day after pickup (no big items)
| Pickup | Akti | Nicosia Rapid |
|---|---:|---:|
| October | 93% of 1,212 | not used |
| 16-20 Nov | 96% of 261 | 100% of 20 |
| 23-26 Nov | 44% of 407 | 58% of 148 |

Different areas, so not a fair contest between couriers.
Akti had 42 parcels waiting on 20 Nov and 173 on 27 Nov. 120 of the 173 were picked up on 27 Nov itself, so the extra pile was about 53.

## 5. Sale-week card orders: what if? (329 orders, 135 late or overdue)
- Courier next day and no failed deliveries: 17 still late (about 118 prevented).
- Kipos never misses the first pickup: 119 still late (about 16 prevented).
- These overlap. Don't add them. 99 of the 135 did catch the first pickup.

## 6. Cost and benefit
Stage 1 is still about 65 late orders a month and +€924 in year 1 (range €248-€1,686). It is built on September and October, which did not change. The 65 is a fixed input in the script, so this is **not** a new test of the plan, and it is a **normal-week** figure.
The average cost per late order reads €1.74 (old) and €1.59 (new). Don't report the fall as an improvement: recent orders have had less time to generate chats, calls and repeat deliveries.

## 7. Meaning
1. The normal-week evidence holds, so Stage 1 stays.
2. The sale is a different problem: the courier stage is the main one for card orders.
3. Proposed sale add-on: shop collection for Limassol, early warning to couriers, longer promised time. Uptake is an assumption.
4. Late figures in the sale may be slightly low: some split orders count as delivered at the first box.

## Reproduce (from the project folder)
`python3 -B -I analysis/scripts/compare_snapshots.py` (tables 2-3)
`python3 -B -I analysis/scripts/black_week_stages.py` (table 4)
`python3 -B -I analysis/scripts/black_week_whatif.py` (section 5)
