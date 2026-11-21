# Cost and benefit analysis: Kipos Home late orders

Made 21 Nov 2026 from data pulled that day. Costs come from Eleni's note in the API docs. Benefits are estimates for an average of September and October, the two complete months.

## Answer

**Start with three cheap changes: check the bank at 14:00, read phone numbers back, and show honest delivery times for big items.**

- They prevent about **65 late orders a month** (range about 47 to 85).
- If the 14:00 check needs no extra pay, they cost about **€27.50 a month and save about €27.30**, so they roughly pay for themselves.
- October's late share would fall from 19.9% to about **14.4%**, and September's from 17.4% to about **11.5%**.
- Wait on the card link, the order form, the 17:00 pickup and the van. The evidence doesn't yet show that they pay back.

## How the money was valued

| Item | Value | Source |
|---|---:|---|
| Average order | €58 | Eleni. Measured: Sep €49.88, Oct €62.57 |
| Gross margin | 35% = €20.30 per order | Eleni |
| Profit used per order kept | **€15.80** (€20.30 less €4.50 courier) | Careful assumption, since we don't know if margin already includes delivery |
| Second delivery attempt | €3.00 | Eleni |
| Wrong-number orders | 13 a month (Sep 8, Oct 18) | Event log |
| Read-back prevents | 70% of them | Assumption |
| Cash saved by read-back | 13 × 70% × €3 = **€27.30 a month** | Calculated |

**The big unknown is how many future orders a late delivery loses.** Eleni doesn't know, and the data can't settle it. The best estimate is that a late first order loses about **0.055 orders within 30 days**, with a likely range from 0 to 0.117. At 45 days the effect is close to zero. These windows are short, so they could miss customers who leave for good.

## Each change on its own

"Needed to pay back" means how many late orders must be prevented to keep one future order.

| Change | Late orders avoided a month | Cost a month | Cash saved a month | Needed to pay back | Verdict |
|---|---:|---:|---:|---|---|
| 14:00 bank check, no extra pay | 59 | €0 | €0 | Nothing | **Do it** |
| 14:00 bank check, €100 extra pay | 59 | €100 | €0 | 1 in 9 | Probably worth it, only at the high end of the evidence |
| Phone number read-back | 6 | €20 | €27.30 | Nothing | **Do it** |
| Honest big-item delivery time | 0 real | €7.50 | €0 | Not a speed-up | **Do it**, since the promise is wrong today |
| Retail card link, 50% use | 5 | €29 | €0 | 1 in 2.7 | Wait, unless the 14:00 check is impossible |
| Phone and Viber order form | 5 | €37.50 | €0 | 1 in 2 | Wait |
| 17:00 courier pickup | 23 | €180 | €0 | 1 in 2 | Wait |

The avoided orders are extra orders added in this sequence, so they can be added up without double counting. The card link would do more on its own (about 22 a month), which is why it is the backup if the bank check can't move.

## Packages

Monthly net result, using €15.80 per order kept:

| Package | Late avoided | Cost | Cash saved | If no orders are kept | At 0.055 (best estimate) | At 0.117 (high estimate) | At 0.25 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Stage 1, no extra pay** | 65 | €27.50 | €27.30 | €0 | +€56 | +€119 | +€256 |
| Stage 1, €100 extra pay | 65 | €127.50 | €27.30 | −€100 | −€44 | +€19 | +€156 |
| Full plan, no extra pay | 74 | €94 | €27.30 | −€67 | −€2 | +€71 | +€227 |
| Full plan, €100 extra pay | 74 | €194 | €27.30 | −€167 | −€102 | −€29 | +€127 |
| Full plan + 17:00, no extra pay | 97 | €274 | €27.30 | −€247 | −€162 | −€67 | +€137 |
| Full plan + 17:00, €100 extra pay | 97 | €374 | €27.30 | −€347 | −€262 | −€167 | +€37 |

Stage 1 is read-back €20 plus big-item wording €7.50, and the wording is a one-off €90 spread over 12 months. From year 2 it costs €20 a month and saves about €7 a month more than it costs. The form is also a one-off (€450), so it costs nothing after year 1.

## The van

The van costs **€2,550 a month**: driver €1,800, lease €450 and fuel €300. It also saves the €4.50 courier fee on each parcel it carries.

| Parcels carried a month | Per working day | Net, courier fee only | Net, also saving cash-on-delivery fees |
|---:|---:|---:|---:|
| 375 | 19 | −€862 | −€610 |
| **567 (break-even)** | 28 | €0 | +€383 |
| 750 (all Limassol and Nicosia) | 38 | +€825 | +€1,330 |

On paper, a van could save money, so "€48 per late order" overstates its cost. It still isn't ready to recommend because one driver would need at least 28 stops a day across two cities. The note also has no figures for insurance, repairs, holiday cover or any minimum in the courier contract. **Test a real route before deciding.**

## What could change the answer

1. **Eleni's hours.** If 14:00 needs extra pay, Stage 1 changes from about break-even to about −€100 a month before any customer value.
2. **When bank payments land.** The data doesn't show this, which is why the 14:00 benefit ranges from 39 to 72 in October.
3. **The value of a customer.** If a late order loses 1 future order in 4, every package pays back.
4. **Assumed inputs.** The €100 for the bank check, €20 for read-back, 70% read-back success and 50% card-link use are our assumptions, not quotes.
5. **Not counted.** Fewer complaint calls (about €10 a month in the recorded sample), bad reviews, refunds and the 57 orders with no delivery record.
