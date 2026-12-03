# Kipos Home: why orders arrive late (Team 3, ΔΕΔ347)

Kipos Home is a fictional garden and home shop in Ypsonas, Limassol, made up for the course. Its website promises **"delivery in 1–2 working days anywhere in Cyprus"**, but about 1 in 5 orders arrives later than that. Our job was to find out why and recommend a fix, with costs.

**Final report:** [`submission/Kipos_Team3_Recommendation_v2.pdf`](submission/Kipos_Team3_Recommendation_v2.pdf) (7 pages). The first version is kept unchanged next to it.

**Our answer:** most of the delay happens inside the shop, not with the courier. We recommend **Stage 1**:

1. Check the bank for transfers at 14:00, before the 15:00 courier pickup (today it's done at about 16:20).
2. Read phone numbers back to customers who order by phone or Viber.
3. Show honest delivery times for big items (ladders, heaters, furniture and so on).

For sale weeks we add a **sale-week plan**: shop collection for Limassol customers, an early warning to both couriers, a longer delivery promise during the sale and the week after, and a stock check of sale products.

Stage 1 prevents about **65 late orders a month** and roughly pays for itself (about +€924 in year 1, range €248 to €1,686).

## How we worked, step by step

Each step below is one commit in this repository, dated when the work was done.

| Date | Step | What we did | Main files |
|---|---|---|---|
| 17 Nov 2026 | 1. First look at the data | Downloaded orders, customers, products and chats from the Kipos API. Wrote our own lateness rule and checked the draft's 19.9% for October. | `analysis/lateness_check.py` |
| 21 Nov 2026 | 2. Event log, phone calls, costs | Measured how long each step takes (order entry, packing, courier, delivery). Transcribed 281 call recordings with AI. Split each late order between its causes. Built the cost and benefit model and tested every option (14:00 bank check, card link, phone form, 17:00 pickup, van). | `analysis/cost_benefit.md`, `analysis/second_analysis_findings.md`, `analysis/scripts/` |
| 23 Nov 2026 | 3. First version (v1) | Wrote the 5-page recommendation PDF with today's process and the process after the fixes, plus the first dashboard. | `submission/Kipos_Team3_Recommendation_v1.pdf`, `submission/build_v1.py`, `submission/Kipos_Team3_Dashboard_v1.html` |
| 29 Nov 2026 | 4. The Black Week sale | Took new data during the sale (23 to 30 Nov) and compared it with normal weeks. Late orders jumped, mostly because the courier fell behind. | `analysis/comparison_21nov_vs_29nov.md`, `analysis/scripts/compare_snapshots.py`, `black_week_*.py` |
| 3 Dec 2026 | 5. Final data | Took the final data after the whole sale and transcribed the last calls (357 in total). Reran every comparison. | `analysis/comparison_29nov_vs_3dec.md`, `analysis/scripts/*_3dec.py`, `analysis/scripts/transcribe_calls.py` |
| 3 Dec 2026 | 6. Second version (v2) dashboard | Built the summary tables for the new dashboard with the final data and the full cost and benefit analysis. | `submission/build_dashboard_v2_data.py`, `submission/dashboard_data_v2/` |
| 3 Dec 2026 | 7. Write-up | Added this README and the full project log. | `README.md`, `HANDOFF.md` |
| 3 Dec 2026 | 8. Final version (v2) PDF | Rebuilt the recommendation with the final data. Added a page on the Black Week sale with a sale-week plan, and a page listing every figure that changed since v1 and why. | `submission/Kipos_Team3_Recommendation_v2.pdf`, `submission/build_v2.py` |
| 3 Dec 2026 | 9. Offline copy of the v2 dashboard | Saved the v2 dashboard as one HTML file that opens with a double-click, like the v1 copy. | `submission/Kipos_Team3_Dashboard_v2.html`, `submission/build_dashboard_v2_offline.py` |

The full diary of what we found and decided, with every number, is in **[HANDOFF.md](HANDOFF.md)**.

## Main findings

- **Late share:** September 17.4%, October 19.9%, early November about 25%.
- **Why October orders were late** (each late order shared between its causes): waiting for the bank transfer check 42%, slow courier trip 16%, missed the 15:00 pickup 13%, big items 13%, other failed deliveries 8%, slow phone or Viber entry 5%, wrong phone number 4%.
- **Bank transfers:** the bank is checked at about 16:20, but the courier collects at 15:00, so transfer orders lose a day. 61% of them were late.
- **Big items** go with a transport company that only collects on Tuesdays and Thursdays, so all of them are late.
- **Lateness didn't get worse within each group.** The rise came from more bank-transfer and big-item orders.
- **Black Week sale (23 to 30 Nov):** 52% of orders were late or overdue, against 22% in normal weeks. The main reason was the courier: Akti delivered the next day for only 44% of sale parcels (93% in October). Its pile of waiting parcels was biggest just after the sale.
- **Cost of doing nothing:** about €371 a month (€4,460 a year).

## Dashboards

- v1 (data from 1 Sep to 21 Nov): https://claude.ai/artifact/BaS7nyqXyJKig5mUdXyLsW (an offline copy is in `submission/`)
- v2 (final 3 Dec data, public): https://claude.ai/artifact/HBFfFyUrt9MBmy3VRVHtJL (an offline copy is in `submission/Kipos_Team3_Dashboard_v2.html`; it opens with a double-click)

## Repository layout

```
analysis/                 findings, comparisons and the scripts behind them
  lateness_check.py       the lateness rule and monthly late shares
  scripts/                event-log, call, cost and Black Week scripts (see its README)
  scripts/plan_model/     the model that tests each fix
submission/               what we hand in: v1 and v2 PDFs, dashboards and their data
HANDOFF.md                full project log
```

## How to rerun

The scripts use the Python standard library only (no pandas). The PDF builders need `reportlab` (`pip install -r requirements.txt`).

1. Get a team API key and save it in a file outside this folder, for example `~/Downloads/kipos.env`, as `KIPOS_API_KEY=...`.
2. Download the data from `https://kipos-home.vercel.app/api/v1` (add `?format=csv` to list endpoints) into `data/`.
3. Run, for example, `python3 -I analysis/lateness_check.py data/`.

## What is not in this repository

- **`data/`** (the raw shop data and call transcripts). It contains customer names, phone numbers and emails, so it is left out on purpose. Every file here has counts or order numbers only.
- **API keys.** They are kept in a separate file that is never committed.

## Assumptions

Kipos Home, its staff (Eleni in accounts and others) and its couriers (Akti Courier, Nicosia Rapid) are fictional and can't be asked questions. Anything only they could answer is written down as an assumption. For example, we assume the 14:00 bank check fits in Eleni's working hours with no extra pay. All assumptions are listed in the PDF (page 5) and in `HANDOFF.md`.
