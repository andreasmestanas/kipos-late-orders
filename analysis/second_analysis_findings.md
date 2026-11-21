# Kipos Home late orders: independent second analysis (revised)

Data pulled 21 Nov 2026. Delivered orders, excluding test customer C00000, using the agreed lateness rule: **3,084 delivered, 598 late**. October, the latest full month: **239 of 1,203 (19.9%)**.

Labels: **[M]** measured directly from the data. **[E]** estimated, with the assumption given.

This version replaces the first one after the lead analyst's seven challenges. Section 8 lists what changed.

## 1. Where the time goes

### How the process runs [M]
- The courier collects at about 15:09. The last parcel to make a same-day handover was packed at 14:46.
- A card or cash order must be **entered by about 14:20** to leave that day. About half of those entered 14:10-14:19 make it, and none entered from 14:30.
- The warehouse stops packing at 17:00.
- A normal courier trip takes 1 working day (2,699 of 2,882 parcels with no failed delivery).
- Transfers are confirmed at a median of 16:19, never before 15:40. Of 583 courier-item transfers handed to Akti, **235 were packed before 17:00 on the confirmation day and 0 were handed over that day** (matches the lead's run exactly).

### Definition of slow transit
A **non-bulky order with no failed delivery that took more than 1 working day from courier handover to delivery**. 117 late orders have this feature.

### Recommended chart: October Shapley split [E]
Each late order's credit is shared fairly among the causes that together made it late, so the total is exactly 239 and the result does not depend on a chosen priority. It is deterministic and reproduced exactly on a second run.

| Cause | Late orders | Share | 95% bootstrap range |
|---|---:|---:|---|
| Transfer payment wait | 100.6 | 42.1% | 36.5-47.4% |
| Slow courier transit | 37.2 | 15.6% | 11.4-19.7% |
| Missed 15:00 pickup | 31.2 | 13.1% | 10.4-15.7% |
| Bulky / transport company | 30.0 | 12.6% | 8.8-16.7% |
| Failed delivery: other | 19.6 | 8.2% | 5.1-11.9% |
| Phone/Viber entry delay | 10.8 | 4.5% | 2.8-6.2% |
| Failed delivery: wrong number | 9.7 | 4.0% | 2.0-6.6% |

Chart note: transfer wait and the 15:00 pickup overlap. If a parcel must be packed by 16:45 to catch a 17:00 pickup, they become 111.6 and 19.8. **Together they stay about 132 (55%) either way.**

### Priority waterfall, all 598 (for reference) [E]
Priority: bulky 78, transfer 297, wrong number 22, other failure 70, entry 36, missed pickup 18, slow transit 77, residual 0 (by construction). Fixed if removed alone: 78 / 297 / 18 / 65 / 27 / 141 / 97.

### Why the lead's 23 and my 77 differ
Both are correct for their own rule. The lead's rule assigns an order to the first feature it has, so "other/courier" is what is left: 23. My 77 are orders that become on time only when the extra courier day is removed. They comprise 23 other/courier, **37 "entered after 15:00"**, 11 transfer and 6 entry.

All 52 late orders in the lead's "entered after 15:00" group had a slow courier trip. Entering after 15:00 alone gives next-day handover and normal delivery on working day 2, which is on time. So that label overstates the shop's part. **Use the Shapley split for the single chart.**

## 2. Which fix helps most per euro

October, real speed-ups only. Bulky orders stay counted as late.

Conservative central case, using timestamps only:
- Money lands evenly through banking hours between the previous check and the confirmation day's check.
- Each day's confirmation batch is replayed from 14:00 with its real spacing.
- Packing takes the 75th percentile time (36 minutes) and uses only free packing capacity (10 parcels an hour less other work).

Low case: 8 parcels an hour, 44 minutes. High case: fitted payment curve, 11 an hour, 29 minutes. **The 39-customer chat sample is no longer used in any figure.**

| Option | Avoided, Oct (range) | Sep | Cost/month | € per avoided (Oct) |
|---|---:|---:|---:|---:|
| Bank check at 14:00 | 58 (39-72) | 60 | ≤ €100 | ≤ €1.7 |
| 17:00 pickup alone | 57 (35 if packed by 16:45) | 56 | €180 | €3.2-5.1 |
| Card link, retail, 50% use, alone | 22 | 22 | €29 | €1.3 |
| Phone read-back (70% effective) | 8 | 2 | €20 | €2.5 |
| Phone/Viber form (removes half of entry delay) | 8 | 3 | €37.50 | €4.7 |
| Next-day retry rule | 2 | 1 | about €0 | small |
| Depot run | ≤ 57 | | €300 | ≥ €5.3 |
| Van | 53 | 46 | €2,550 gross | €48 gross |
| Second courier | cannot estimate (12 delivered) | | | |
| Honest bulky promise | 0 real (30 stop counting) | 0 (12) | €7.50 | not a speed-up |

**Is 13:00 feasible?** Not shown. Eleni's logged activity runs only 15:40-17:01 and her note says "afternoons, 20 hours a week", so her start time is unknown. A 14:00 start would fit four hours ending at 18:00, but that is an inference: **ask her**. A 13:00 check also adds nothing reliable in the replay (Oct 60 vs 58, Sep 53 vs 60), so I withdraw it.

**Card link after the bank check.** On top of the other package items, retail link at 50% use adds **7 in October (range 7-12) and 3 in September (2-6)**, about €4-10 each. Include it: it is cheap and still works if the check cannot move.

### Recommended package [E]
**14:00 bank check + phone read-back + phone/Viber form + retail card link**, plus the honest bulky wording, which is not counted as a fix.

- Each order is counted once in a single joint replay, so options do not double count.
- Cost: **up to about €194 a month**: check €100, read-back €20, form €37.50, link €29, bulky wording €7.50. One-off costs (€540) are spread over 12 months.
- **October: 79 late orders avoided (65-93). Late share 19.9% to 13.3% (12.1-14.5%).**
- September check: 70 avoided (57-91). Late share 17.4% to 10.9% (9.0-12.1%).
- With the new bulky promise as well, October would report about 10.8%, but that extra drop is a changed promise and not faster delivery.

**Next decision, 17:00 pickup.** It adds about **24 more in October** (14-26; 16 if packed by 16:45) and 21 in September, at about **€7-13 each**. That takes October to about 11.3% for about €374 a month. It is a credible second step and is cost-effective if a late order costs Kipos more than about €10.

### Van break-even, shown in full
October Limassol + Nicosia courier parcels, not cancelled, shipped, duplicates removed: **750**, of which 202 cash on delivery.

- Van monthly cost: €1,800 driver + €450 lease + €300 fuel = **€2,550**.
- Courier fee only: €2,550 / €4.50 = **567 parcels** (75.6% of 750, 28 a working day).
- If the €2.50 cash fee is also saved: average saving (750 x €4.50 + 202 x €2.50) / 750 = €5.17, so €2,550 / €5.17 = **493 parcels** (65.7%, 25 a day).

This is arithmetic only. It ignores route capacity, driver cover, parcels over 5 kg and contract terms. **Use 567 if quoted at all, and keep it out of the headline.** The van reaches 111 late orders and fixes about 53 in October, assuming the same speed as a 17:00 pickup and no slow transit. The handoff's "at most 49" leaves out transfers.

## 3. Is lateness getting worse?

**Figure to publish:** Sep **17.4%**, Oct **19.9%**, November orders placed 1-11 Nov **25.4%, provisional** (128 of 503, 95% range 21.8-29.4%). Those November orders have had at least 7 working days, the slowest bulky time seen.

| Treatment of the 57 stuck orders | Sep | Oct | Nov 1-11 |
|---|---:|---:|---:|
| (a) Excluded (**publish**) | 17.4% | 19.9% | 25.4% |
| (b) Counted late | 18.6% | 22.0% | 26.6% |
| (c) On time if last out for delivery was by the deadline | 17.1% | 19.9% | 25.0% |

- Cancelled, returned (36) and never-paid orders are excluded from all three. Returns are reported separately.
- The 3 November orders still open and already overdue count as late. Without them, November is 25.0% (125 of 500).
- My earlier 19.7 / 23.1 / 25.8% counted returned and stuck orders as missed. **Withdrawn.**
- **The rise is mostly mix.** Bulky went 1.2% to 5.2% of orders and transfers 16.4% to 21.5%. November at September's group rates would be 23.7%, so mix explains about **79%** of the 8-point rise. Group rates: transfer 65.0 / 61.3 / 63.0%, other 6.8 / 7.5 / 9.2%, bulky 92 / 100 / 100%.
- **Caution:** on the same calendar days (1-11) the months are 21.0%, 17.4% and 25.4%, so the path is not smooth. October and November ranges overlap slightly. The small rise in "other" orders is not clearly real.

## 4. The 57 stuck orders

- [M] Last courier scan 10-78 days ago and no delivery record: 2.1% of the 2,694 orders that went out at least 10 days ago. All Akti. Value €4,204 (44 prepaid, €3,798; 13 cash on delivery, €406).
- [M] No pattern by district, payment, channel, account type, failed delivery, weekday or month. Closest: month (Sep 1.5%, Oct 2.7%, p about 0.12) and out-for-delivery hour (p about 0.09). They are spread over 31 days.
- [M] 17 of the 57 (29.8%) ordered again, against 28.6% of delivered orders. Weak evidence against mass loss.
- **Conclusion:** this fits random missing scans but does not prove delivery. Only Akti's proof of delivery settles it.

## 5. What the team has missed

1. **Remote villages, not just Paphos [M].** Testing all **38 towns** with a strict multiple-testing threshold (p < 0.0013), **7 stand out**: Tsada, Polis Chrysochous, Kathikas (Paphos), Agros, Omodos, Platres (Limassol) and Kakopetria (Nicosia). My first version named only three because it skipped towns with fewer than 15 orders.
   - Slow transit: **85 of 126 (67%) against 98 of 2,756 (3.6%)** elsewhere.
   - Holds each month after excluding transfer, bulky and failed orders: Sep 31/42 vs 25/815, Oct 29/46 vs 41/865, Nov 13/20 vs 18/562.
   - Out-of-sample check: towns flagged on Sep+Oct only were slow on 10 of 17 November parcels, against 29 of 715 elsewhere.
   - These 7 towns have 138 delivered orders and 63 late. Each town is small, and "remote" is my reading of the list.
2. **Double-entered orders [M].** 10 pairs, each sharing one tracking number (€563). In 5 transfer pairs, payment was confirmed on both, so Eleni should check nobody was charged twice. Effect on October's late rate: 19.9% to 19.6%.
3. **Cash refusals are not linked to lateness [M].** 5.3% on day 1, 5.1% on day 2, 1 of 60 later. By channel: web 9.5%, phone 2.2%, Viber 0.9%.
4. **Failed deliveries concentrate in cash orders [M]:** 14.5%, against 1.8% for card.
5. **Repeat purchase: no reliable effect [E].** Raw 45-day figures are 30.7% (late) vs 22.8%, because trade customers both reorder and pay by transfer. Adjusted difference: -0.3 points at 45 days (95% range -9.2 to +8.7), about -5.5 at 30 days (-11.7 to +0.6). **Do not claim either way.**
6. **Retail transfers are the worst group [M]:** 72.4% late (147 of 203), against 56.5% for trade. Their full October card fee would be €58, against €627 for all transfers.

## 6. Handoff claims that are wrong or weak

| Claim | Verdict |
|---|---|
| "Getting worse isn't supported" | **Too strong.** The rate rose; about 79% of the rise is mix |
| November 21.4% | **Understated** by unfinished orders. 25.4% for orders placed 1-11 Nov |
| Van reaches "at most 49" | **Wrong.** Reach 111, fixes about 53 |
| 15:00 pickup "about 5" a month | **Understated.** Leaves out transfers. Alone it affects 57 in October (11 non-transfer) |
| 163 failed, 35 of 36 returns after failure | **Slightly wrong.** 164 and 36 of 36, because Nicosia Rapid logs "Failed attempt" |
| Entry delay 7% vs 28% late | **Confounded by time of day.** Weekday 08:00-14:00 orders: 5.2% vs 15.0%. Other times: 23.8% vs 25.6% |
| Card fees about €627 | **Only at 100% use including trade.** Retail is €58 |
| 9 double entries | **Now 10** |
| Stuck orders "probably delivered" | **Plausible, unproven** |
| "What is left for the courier is small" | **Weak.** Slow transit plus non-wrong-number failures: up to about 24% of October lateness |
| Transfers "lose one day" | **Incomplete.** Customer payment timing is mixed in |

## 7. Least certain conclusions

1. **Bank-check benefit (39-72 in October).** Actual bank receipt times are not in the data, so the size depends on an assumption about when money lands.
2. **Whether 14:00 works.** Eleni's start time is unknown, and packing capacity is a proxy from observed hourly volumes.
3. **November's 25.4%.** It covers only 11 days of orders during a seasonal bulky peak and may not represent the month.

## 8. Changes after the lead's challenges

| # | Result |
|---|---|
| 1 | **Changed.** Withdrew 19.7 / 23.1 / 25.8%. Publish 17.4 / 19.9 / 25.4% (provisional) |
| 2 | **Changed.** Withdrew 13:00 and the 93 figure. Now 14:00: 58 (39-72), timestamps only |
| 3 | **Changed.** Retail link added to the package; adds 7 in October |
| 4 | **Changed.** Headline is real speed-ups: 79 avoided (65-93), 19.9% to 13.3% |
| 5 | **Strengthened and corrected.** 7 towns of 38, holds each month and out of sample |
| 6 | **Kept.** Shapley reproducible; definition and reconciliation added |
| 7 | **Changed.** Calculation shown; 567 is the safer break-even |

## Files

Scripts are in this folder: `base.py`, `engine.py`, `waterfall.py`, `options.py`, `optlib.py`, `final.py`, checks `e1.py` to `e11.py`, and challenge responses `r0.py` to `r3.py`. Run with `python3 -I`.
