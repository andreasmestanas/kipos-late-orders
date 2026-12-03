# Handoff: Kipos Home late orders (Team 3, ΔΕΔ347)

Last updated 3 Dec 2026 (evening). Read this first if you're picking the work up, whether you're a teammate or a new Claude session.

## Current status (3 Dec 2026, evening)

- **Final upload deadline: Thursday 3 Dec 2026, 23:59** (the upload page says so; earlier notes wrongly said 4 Dec). One member uploads for the whole team. The form asks for the PDF (at most 20 MB), **the repository as a zip with the final version only (at most 50 MB)**, and the dashboard address. The zip is `bpa347/Kipos_Team3_Repository.zip` (remade 3 Dec 17:38 from commit cee8092: no `data/`, no git history, checked for personal data and keys). **It leaves out the v1 files** (v1 PDF, v1 dashboard copy, `build_v1.py`, `build_dashboard_data.py`, `dashboard_data/`) so it holds the final version only. Its README, `requirements.txt` and a comment in `build_v2.py` were changed to match and point to GitHub for v1. The repo itself and GitHub are unchanged. The team submits three things, all ready:

  | What | Where | Status |
  |---|---|---|
  | v2 PDF | `submission/Kipos_Team3_Recommendation_v2.pdf` ([on GitHub](https://github.com/andreasmestanas/kipos-late-orders/blob/main/submission/Kipos_Team3_Recommendation_v2.pdf)) | Ready. 7 pages, final 3 Dec data |
  | Dashboard | https://claude.ai/artifact/HBFfFyUrt9MBmy3VRVHtJL ("Kipos Late Orders") | Public (anyone with the link, checked twice on 3 Dec) |
  | Repo | https://github.com/andreasmestanas/kipos-late-orders | Public since 3 Dec, 9 dated steps, README |

- **v2 PDF:** recommendation, plan and money, Black Week sale with the sale-week plan, what changed since v1 (page 4), both process diagrams, method and assumptions. Built by `submission/build_v2.py`. **No team names, by decision (3 Dec).** It presents the sale-week plan as the team's proposal, and the team agreed it before the upload (3 Dec).
- **v2 dashboard:** final 3 Dec data and the full cost and benefit analysis. It replaces the v1 link for the final upload. An offline copy is in `submission/Kipos_Team3_Dashboard_v2.html`. The v1 dashboard (`…BaS7nyqXyJKig5mUdXyLsW`) and v1 PDF are unchanged, as the baseline.
- **Final version uploaded by Andreas on 3 Dec 2026, by about 17:51 Cyprus time** (before the 23:59 deadline): `Kipos_Team3_Recommendation_v2.pdf`, `Kipos_Team3_Repository.zip` (final version only, no v1 files) and the dashboard address https://claude.ai/artifact/HBFfFyUrt9MBmy3VRVHtJL. Copies of what was uploaded are on Andreas's Desktop.
- **Checks done before the upload (confirmed by Andreas, 3 Dec):** the team agreed the sale-week plan, and the dashboard link was opened in a private browser window.
- **Still to do:** prepare the presentation (4 Dec).
- **The v1 upload (24 Nov) is still unconfirmed.** Nobody has recorded whether, when or by whom it was uploaded.
- **Final data:** saved 3 Dec, 14:10 (`data/snapshot-2026-12-03/`), all 357 calls transcribed. See "Update 3 Dec 2026" below.

### v1 submission notes (written 24 Nov)

- **First version due: Tuesday 24 Nov 2026, 23:59.** One team member uploads for the whole team. The upload page asks for the recommendation with the diagrams as they are now, as **one PDF (at most 20 MB)**, plus a dashboard address, which can stay empty.
- **The PDF is ready but not known to be uploaded:** `submission/Kipos_Team3_Recommendation_v1.pdf` (5 pages: 2-page recommendation, today's process, process after the fixes, method and assumptions).
- **PDF labels (changed 23 Nov at Andreas's request):** there is **no "To:" line**, so the header starts "From: Team 3, ΔΕΔ347". Don't add Andreas Kyriakou back: who that is and how the name is spelled are unconfirmed, and a customer in the shop data has the same name. The data period now reads **"Data: 1 Sep to 21 Nov 2026"** on page 1 and in every footer. Page 5 now says the submitted dashboard will be updated for the final version. Anyone holding an earlier copy should replace it.
- **Dashboard for the upload box:** https://claude.ai/artifact/BaS7nyqXyJKig5mUdXyLsW. This is the link to paste. It uses the same 1 Sep to 21 Nov data as the PDF and holds totals only. **Link sharing is on ("anyone with the link", checked 24 Nov).** It still hasn't been opened in a private browser window as a final test. The saved copy can't go in the upload box because the box needs a web address. Don't paste the findings page link (`…93TEFDuP81aqxcAxTjir8G`) by mistake.
- **Before uploading:** the team should agree on the recommendation, add team names if required, and choose who uploads. The PDF was made without seeing Michalis's draft or any team diagrams, and it says to wait on the 17:00 pickup, while the draft proposes it.
- **Final presentation: 4 Dec 2026.** The team will be asked how the work changed since this first version. **Keep the v1 PDF unchanged** and save later versions as v2 and so on, recording each changed figure and why.
- **Eleni, Akti Courier and the other characters are fictional and can't be contacted.** Anything only they could answer goes in the report as an assumption or open point.

## The project

Kipos Home is a fictional garden and home shop in Ypsonas, Limassol, made up for the course. The website promises **"delivery in 1–2 working days anywhere in Cyprus"**, and many orders arrive later. Team 3 has to explain why and recommend a fix, with costs taken from Eleni's (accounts) note.

Michalis Kalli has a draft recommendation addressed to Andreas Kyriakou, "Late orders at Kipos Home: recommendation (draft 1)". It concludes that most of the delay happens inside Kipos, not with the courier. It proposes option C (fix the process) plus the 17:00 courier pickup, and no van.

## Access

- **API:** `https://kipos-home.vercel.app/api/v1`. Send the header `X-API-Key: <team key>`. `GET /whoami` should return `team-3`.
- **Key:** stored in `~/Downloads/kipos.env` (`KIPOS_API_KEY`; it also holds `KIPOS_API_URL` and `OPENROUTER_API_KEY`). **Never commit it or paste it into code.** Load it with `set -a; source ~/Downloads/kipos.env; set +a`.
- **Back office:** `https://kipos-home.vercel.app/admin`. Sign in with the same key. It shows the same data as the API, with CSV export.
- **Docs:** `https://kipos-home.vercel.app/docs/`.
- **`?format=csv`** on any list endpoint returns the whole list as one file, with no paging.
- **Event log (`/events`)** has been open since 19 Nov 2026. `?format=csv` works.
- **Calls (`/calls`)** can't be exported as CSV. List them page by page. Each record has a recording link, but no phone number or order number.
- **Python:** this Mac's python.org Python 3.14 hits `CERTIFICATE_VERIFY_FAILED` on HTTPS. Either run `/Applications/Python 3.14/Install Certificates.command` once, or pass `ssl.create_default_context(cafile="/etc/ssl/cert.pem")`. pandas is **not** installed; the scripts use the standard library only.

## Files

| Path | What it is |
|---|---|
| `data/orders.csv`, `customers.csv`, `products.csv`, `chats.csv` | Snapshot taken **17 Nov 2026** (3,208 orders, 2,522 customers, 85 products, 1,055 chats). Contains personal data (names, phones, emails): **keep it out of git and out of any shared pages**. |
| `data/snapshot-2026-11-21/` | Snapshot taken **21 Nov 2026** (3,375 orders, 2,590 customers, 85 products, 5,069 chat messages, 23,299 events), plus `calls/transcripts.jsonl` (281 calls) and `calls/calls.json`. Contains personal data: **keep it out of git and out of any shared pages**. |
| `data/snapshot-2026-11-29/` | Snapshot taken **29 Nov 2026, about 17:50 Cyprus time** (4,335 orders, 3,380 customers, 85 products, 1,282 chats / 5,938 messages, 28,897 events), plus `calls/calls.json` and `calls/transcripts.jsonl` (327 calls: the 281 old ones plus 46 new). Contains personal data: **keep it out of git and out of any shared pages**. |
| `data/snapshot-2026-12-03/` | **Final snapshot, 3 Dec 2026 14:10 Cyprus time** (4,649 orders, 3,585 customers, 85 products, 1,510 chats, 31,912 events), plus `calls/calls.json` and `calls/transcripts.jsonl` (357 calls, all transcribed). Contains personal data: **keep it out of git and out of any shared pages**. |
| `analysis/comparison_29nov_vs_3dec.md` | **Final sale figures and what changed since 29 Nov. Start here for v2.** No personal data. |
| `analysis/scripts/*_3dec.py` | The three comparison scripts rerun on the 3 Dec snapshot with the whole sale (23–30 Nov). |
| `analysis/scripts/transcribe_calls.py` | Transcribes call recordings not yet in a `transcripts.jsonl` (OpenRouter, `google/gemini-3.8-flash`, same prompt since 21 Nov, $3 cap). Needs `OPENROUTER_API_KEY` from `kipos.env`. |
| `analysis/comparison_21nov_vs_29nov.md` | Old data against new, and normal weeks against the sale. No personal data. **Start here for "what changed since v1".** |
| `analysis/scripts/compare_snapshots.py`, `black_week_stages.py`, `black_week_whatif.py` | Scripts behind that comparison. The snapshot folders and the "now" times are written inside them, so change both for newer data. |
| `analysis/lateness_check.py` | Independent lateness analysis. Run it with `python3 -I analysis/lateness_check.py data/`. |
| `analysis/scripts/` | Scripts for the plan estimates, late-order costs and cause split. They use the 21 Nov snapshot, with no network or API keys. Start with its `README.md`. |
| `analysis/second_analysis_findings.md` | Full notes from the independent second analysis, including what changed after the challenges. |
| `analysis/cost_benefit.md` | Full cost and benefit analysis (21 Nov). No personal data. |
| `analysis/late_order_costs.csv` | Estimated cost of each of the 598 late orders (21 Nov). Order numbers only, no customer details. |
| `submission/Kipos_Team3_Recommendation_v1.pdf` | **First-version PDF for the 24 Nov upload.** Uses data from 1 Sep to 21 Nov 2026. No customer names, phone numbers, emails or order numbers. Keep it unchanged as the baseline for 4 Dec. |
| `submission/Kipos_Team3_Recommendation_v2.pdf`, `submission/build_v2.py` | **Final-version PDF (3 Dec data)** and its builder. New figures checked on the 3 Dec snapshot: 63 stuck orders (€4,222 prepaid, 15 cash on delivery worth €480), 14 shared-tracking pairs (6 with a transfer confirmed on both; the same method gives 10 and 5 on 21 Nov), normal-week entry medians 2.6 h phone and 15.7 h Viber, normal-week failed deliveries 164 (5.0%; 80.8% late against 15.1%). |
| `submission/Kipos_Team3_Dashboard_v2.html`, `submission/build_dashboard_v2_offline.py` | Offline copy of the v2 dashboard (3 Dec data), like the v1 one: opens with a double-click, no internet needed. The builder reuses the v1 copy's style and chart library and builds in the 14 tables from `dashboard_data_v2/`. Run it from the `project` folder with `python3 -B -I submission/build_dashboard_v2_offline.py`. It's a hand-made copy, so its layout differs slightly from the online page; the numbers are the same. |
| `requirements.txt` | `reportlab`, needed only for the PDF builders. |
| `submission/build_v1.py` | Builds that PDF. Needs `reportlab` and macOS Arial; reportlab isn't installed in the system Python, so use a virtual environment. Copy it to `build_v2.py` for the next version so v1 stays reproducible. |
| `submission/Kipos_Team3_Dashboard_v1.html` | Offline copy of the v1 dashboard. Opens with a double-click. Keep it unchanged as the baseline for 4 Dec, even after the online dashboard is updated. |
| `submission/dashboard_data/` | The five summary tables behind the dashboard (monthly, weekly, order type, causes, options). Counts only, with no customer details. |
| `submission/build_dashboard_v2_data.py` | Builds the 14 summary tables behind the v2 dashboard from the 3 Dec snapshot. Cost and benefit figures are copied in from `analysis/cost_benefit.md`. Run it from the `project` folder with `python3 -B -I submission/build_dashboard_v2_data.py`. |
| `submission/dashboard_data_v2/` | Those 14 tables, as JSON (`{rows, meta}`). Counts only, with no customer details. They are uploaded to the v2 dashboard as its data. |
| `submission/build_dashboard_data.py` | Rebuilds those tables from the 21 Nov snapshot. Run it from the `project` folder with `python3 -B -I submission/build_dashboard_data.py`. For newer data, change the snapshot folder and its built-in check of the Sep, Oct and Nov totals. |
| `kipos.env.textClipping` | Useless leftover (it only contains the word "kipos.env"). Safe to delete. |
| `README.md`, `.gitignore` | Front page of the GitHub repository and the list of files git must skip (`data/`, keys, clutter). |

## Lateness rule used

An order is late if it's delivered after the end of the **2nd working day following the order date**. All times are converted to Cyprus time first; the API gives UTC. Working days are Monday to Friday, minus the **1 and 28 October** holidays. The count starts from `order_date`, when the customer ordered, not `created_at`. Delivered orders only. Test customer **C00000** excluded. This reproduces the draft's 19.9% for October.

## Findings (independently checked)

- Late share: **Sep 17.4%, Oct 19.9% (239 / 1,203), Nov so far 20.4%**. November is incomplete: 136 of its orders weren't delivered yet.
- October by group:
  - bank transfer: 61% late (58% of all late orders)
  - bulky: 100% late (13%)
  - card or cash on delivery: 7.5% late (30%)
- **Transfers:** staff tell customers in 48 chats that accounts checks the bank at about 16:00, while the courier collects at 15:00. Transfers usually land on working day 3, consistent with losing one day.
- **Bulky items** (9 SKUs shipped by transport company: ladders, heaters, stove, furniture, Christmas tree) take 3 to 7 working days. The transport company collects Tuesdays and Thursdays.
- **Phone and Viber orders:** entry delay medians are 2.6 h (phone) and 15.7 h (Viber). Late rate is 7% when entered within 4 h and 28% when entered later.
- **15:00 pickup:** card and cash-on-delivery orders created between 15:00 and 17:00 are late 11.7% of the time, against 6.7% for orders created before 15:00. That's about 5 extra late orders a month.
- **Option costs check out:**
  - van reaches about 111 late orders in October and fixes about 53 (corrected 21 Nov; the earlier "at most 49" left out transfers)
  - 752 Limassol and Nicosia parcels a month = €3,384 in courier fees
  - card fees on transfers ≈ €627 a month
- **Data quality:** no duplicate order IDs, no unknown products or customers, no totals that disagree with their items. There are 9 likely double-entered phone or Viber pairs (e.g. KH-25255/KH-25256).

## Update 21 Nov 2026: event log and phone calls

Live data checked on 21 Nov: 3,375 orders, 2,590 customers, 85 products, 1,101 chats, 23,299 events, 281 call recordings. The 21 Nov data and call transcripts are saved in `data/snapshot-2026-11-21/`. The files directly in `data/` are still the 17 Nov snapshot.

**Late share:** Sep 17.4% and Oct 19.9% are unchanged. For November, use **about 25% for orders placed 1–11 Nov (provisional, likely range 22–29%)**. The simple "so far" figure of 21.4% (171 / 800) is too low because many late orders hadn't arrived yet. About 79% of the rise since September comes from more bank transfer and big-item orders.

**Event log confirms:**
- Transfers are confirmed at about 16:19 (median) and the courier collects at about 15:09. All 612 transfer confirmations were after 15:00, and Eleni made all of them.
- Order entry takes a median of 2.5 h for phone and 15.5 h for Viber.
- Other median step times: packed → courier 5.4 h, courier → out for delivery 17.2 h, out for delivery → delivered 5.0 h.

**Stuck orders (now 57, with no delivery record 10 to 78 days after going out):**
- **2 arrived:** KH-26898 (customer chat CH-00903) and KH-25385 (customer call CL-00281).
- **2 to check first, both prepaid:** KH-26138 (wrong phone number fixed on 9 Oct, no delivery try logged afterwards) and KH-26694 (failed, number fixed, sent out again on 23 Oct, then nothing).
- **1 unclear:** KH-25435 (customer still waiting on 21 Sep, no later contact).
- **52 unknown.** Only Akti Courier can confirm them. Eleni can also check whether Akti paid over the cash for the 13 cash-on-delivery orders.

**Phone calls (281 transcribed with OpenRouter, about $1.29):**
- **The recordings are only a sample.** Call IDs reach 1,372 but only 281 recordings exist, and almost none are customers placing an order. Don't treat call counts as totals.
- **Failed deliveries:** 164 orders (4.9%), counting Nicosia Rapid's "Failed attempt". 80.5% of those delivered were late, against 14.6% of courier orders with no failure. They are 99 of 598 late orders (about 1 in 6). Some would have been late anyway.
- **Wrong phone numbers:** 33 orders needed a fix, all phone or Viber and none from the website. 25 of the 29 delivered were late.
- **Cash on delivery:** 34 of 36 returned orders, and all 36 returns followed a failed delivery. Returned orders are worth about €1,757. In 3 of the 4 staff calls about refused parcels, the customer had found it cheaper elsewhere (tiny sample).
- **Bulky items:** customers complain that the website doesn't warn them. Staff sometimes wrongly say a bulky item is "with the courier" (confirmed in 2 calls, a word search suggests up to 10).
- **One person for transfers:** only Eleni can mark a transfer as paid, even when the customer has proof.
- **Customer handling:** about half the calls are about an existing order, and Monday is the busiest day. The 4 outgoing calls were all about refused parcels, none warned of a delay. Staff usually can't give a delivery day. In 12 calls they mention noting a complaint on paper.
- **Customers at risk:** 2 threatened an online review, 1 said they may order elsewhere and 1 mentioned getting their money back.
- **Don't argue phone-time savings:** the 281 calls total about 4.5 hours, roughly €45 of staff time. Keeping customers is the stronger argument.

## Second analysis and cost-benefit result (21 Nov 2026)

Two independent analyses challenged each other, and the plan replay was rerun. Full tables are in `analysis/cost_benefit.md`.

**Causes of October lateness (each late order shared fairly between its causes):** bank transfer wait 42.1%, slow courier trip 15.6%, missed 15:00 pickup 13.1%, big items 12.6%, other failed delivery 8.2%, slow phone/Viber entry 4.5%, wrong phone number 4.0%.

**Recommendation: start with Stage 1.**
- Check the bank at 14:00, read phone numbers back, and show honest delivery times for big items.
- It prevents about 65 late orders a month (about 47–85). October would fall from 19.9% to about 14.4%, and September from 17.4% to about 11.5%.
- **Decision (21 Nov): Eleni won't want extra pay, so use the no-extra-pay numbers.** It costs about €27.50 a month and saves about €27.30 in repeat deliveries, so it roughly pays for itself before counting staff time or kept customers.
- Stated assumption, because Eleni can't be asked: 14:00 fits inside her existing hours. The log only shows her working from about 15:40 to 17:00. At €100 a month extra pay, year 1 becomes about −€276.

**Cost of late orders:**
- Each late order costs about **€1.74** (range €0.87–€2.72). About €0.87 is traceable (repeat deliveries, staff time), and the rest is estimated lost future profit. Failed-delivery orders cost the most, at about €4.58.
- **Changing nothing costs about €371 a month, or €4,460 a year** (range €2,230–€6,970), based on about 214 late orders a month.
- **The three fixes gain about €924 in year 1** (range €248–€1,686): repeat deliveries +€328, staff time +€250, kept sales +€676, cost −€330. From year 2 the gain is about €1,014 a year.
- With no extra pay, adding the card link and form lowers the year 1 result to +€264. Also adding the 17:00 pickup makes it −€1,571.
- Assumptions: 3 minutes of staff time per chat, €10 an hour, €15.80 profit per kept order, 0.055 future orders lost per late order.
- Not included: the 57 orders with no delivery record (€4,204, of which €3,798 was prepaid).

**Wait on these for now:**
- Retail card link: €29 a month, needs 1 kept order per 2.7 late orders prevented. Use it as the backup if the 14:00 check is impossible.
- Phone/Viber form: €37.50 a month in year 1, needs 1 in 2.
- 17:00 pickup: €180 a month, needs 1 in 2.
- Van: breaks even at 567 parcels a month (28 a working day). It could save money on paper, but needs a real route test and costs the note doesn't include.

**Main uncertainty:** the value of a kept customer. The best estimate is 0.055 future orders lost per late order within 30 days (range 0 to 0.117), and about zero at 45 days. These windows may miss customers who leave for good.

**Other findings:**
- Seven remote towns (Tsada, Polis Chrysochous, Kathikas, Agros, Omodos, Platres, Kakopetria) have slow courier trips on 67% of parcels, against 3.6% elsewhere.
- Ten pairs of orders share a tracking number. In five pairs, a transfer was confirmed on both, so someone should check for double payment.
- **Current findings page:** https://claude.ai/artifact/93TEFDuP81aqxcAxTjir8G. It is private until shared from its Share menu. The earlier page was deleted.
- The scripts behind the plan estimates are saved in `analysis/scripts/`. Its `README.md` explains how to rerun them.

## Live data check (23 Nov 2026)

The v1 PDF deliberately stays on the 21 Nov data. The live data was compared on 23 Nov, but the full cost model wasn't rerun, and the 23 Nov pull wasn't saved to `data/`.

- **Unchanged:** Sep 17.4%, Oct 19.9%, and orders placed 1–11 Nov (about 25%). No order from those dates changed status or delivery time, so the Sep and Oct based plan still stands.
- **Moved (21 Nov → 23 Nov):** orders 3,375 → 3,505, delivered 3,084 → 3,129, late 598 → 615, November "so far" 21.4% → 22.2%, stuck orders 57 → 60, wrong-number fixes 33 → 34, transfers confirmed by accounts 612 → 630, call recordings 281 → 294.

## v2 dashboard (3 Dec 2026)

https://claude.ai/artifact/HBFfFyUrt9MBmy3VRVHtJL. Public since 3 Dec (anyone with the link).

- **Sections:**
  - headline tiles
  - weekly late share
  - table of every period
  - late share by order type (normal weeks against the sale)
  - October causes
  - the sale: courier next-day delivery, Akti's pile of waiting parcels, the what-if, split orders
  - cost and benefit: cost of late orders, each change on its own, Stage 1 year-1 breakdown, packages, van
  - recommendation and sale add-on
  - folded section with method and assumptions
- **Data:** 14 attached files from `submission/dashboard_data_v2/`. They are fixed at the 3 Dec snapshot and don't update by themselves. Anyone who can open the page can download them from Sources.
- **To update:** rerun the build script, upload each JSON to the artifact again, and point the matching dataset at the new file.
- The first automatic check found overlapping labels in the what-if chart, which were fixed. The second check didn't run because the page wasn't on screen. **Look the page over once before presenting.**

## Update 3 Dec 2026: final data, whole sale

Full tables are in `analysis/comparison_29nov_vs_3dec.md`. The sale is over and every sale order is due, so these figures are **final** (91 sale orders are overdue but still open).

- **Normal weeks unchanged:** Sep 17.4%, Oct 19.9%, 1-11 Nov 25.0%, 12-18 Nov 23.0%. 764 transfers confirmed, median 16:20, none before 15:00. **Stage 1 stays.**
- **Whole sale, 23-30 Nov:** 1,138 orders, 170 per working day, **52.1% late or overdue** (normal 21.7%). Card 42.4%, cash on delivery 53.3%, transfer 84.4%, big items 100%.
- **Split orders 14 → 25.** The order record keeps the first box's date. Counting the last box, all 25 were late (13 by the first box), so the sale figure is about 53%. 4 customers are still waiting for the second box.
- **Courier:** Akti went out the next day for 44% of sale parcels (October 93%), Nicosia Rapid 65%. **The Akti extra pile peaked after the sale**: 53 (27 Nov), 65 (30 Nov), 103 (1 Dec), 67 (2 Dec). Parcels picked up 1 Dec still only went out next day 45% of the time, so early December orders will probably be late too.
- **What if, sale card orders (729, 309 late or overdue):** courier next day with no failures leaves 42 late (about 267 prevented); Kipos never missing the first pickup leaves 253 (about 56 prevented). These overlap. Kipos missed the first pickup for 20% of sale card orders (October 4%).
- Failed deliveries were not worse in the sale (4.2% against 5.6% in Oct). Stuck orders still 63 (€4,701).
- **30 new calls (30 Nov-2 Dec, $0.15):** 12 about transfer orders (mostly trade customers), 4 about a missing item from a split order (new theme), 3 missed courier calls, 1 wrong number, 1 big item, 2 asking for a manager. Two were waiting for the accounts check, paid at 15:45 and about 17:00, so **a 14:00 check would catch neither**. Across all calls, a 14:00 check would catch 5 of 8.
- **For the sale add-on:** 1 in 5 of Akti's 340 Limassol parcels = 68 fewer, about €306. Make the longer sale promise also cover the week after a sale, and consider checking stock of sale products beforehand (split orders).

## Update 29 Nov 2026: Black Week and new data

Provisional record, superseded by 3 Dec above.

Full tables are in `analysis/comparison_21nov_vs_29nov.md`. **Provisional:** the sale (23 to 30 Nov, 30% off about 40 products, according to staff chats) wasn't over and many orders were open.

**What didn't change:** Sep 17.4%, Oct 19.9%, 1-11 Nov 25.0%. Accounts has now confirmed 706 transfers, none before 15:00, with a median of 16:19. Stage 1 stays. The 65 late orders a month and +€924 are **normal-week figures**. They were not retested: they rest on Sep and Oct, and 65 is a fixed input in the script.

**What changed:**
- Late orders 598 → 813, late share of all delivered 19.4% → 22.4%. Don't quote that rise alone, because it mixes normal weeks with the sale.
- 12-18 Nov 16.6% → 23.0%, because open late orders arrived.
- Orders per working day: 52 (1 Sep-18 Nov) → 177 (23-25 Nov). Two shop staff joined the three packers from 23 Nov.
- Late or overdue, normal → sale (orders placed 23-25 Nov): all 21.7% → 49.9%, card 7.0% → 41.0%, cash on delivery 15.2% → 48.6%, transfer 63.9% → 78.9%, big items 98.8% → 100%.
- Nicosia Rapid has collected nearly all Nicosia courier parcels since 18 Nov.

**Why card orders became late (329 orders placed 23-25 Nov, 135 late or overdue):**
- Mostly the courier stage. 99 of the 135 caught the first possible pickup and were still late. Kipos missed that pickup for 14% of all 329, against 4% in October.
- Out for delivery the working day after pickup: Akti 93% (Oct) → 44% (179 of 407, 23-26 Nov). Nicosia Rapid 100% (20 parcels, 16-20 Nov) → 58% (86 of 148). Different areas, so not a fair comparison.
- What if: couriers out next day and no failed deliveries, 17 still late; Kipos never misses first pickup, 119 still late. The two overlap, so don't add them.
- Akti had 173 parcels waiting on 27 Nov, but 120 were picked up that day. The extra pile is about **53**, so don't present 42 → 173 as the whole backlog.
- Why the couriers are slow isn't in the log. Too few drivers is a guess.
- Card orders created 23-26 Nov that missed first pickup: 36 were packed in time (reason unknown) and 33 were packed too late.

**Split orders:** 14 orders were packed twice, all starting 23 Nov or later. Some were marked delivered at the first box, so sale lateness may be slightly understated. Stock shortage is only a likely reason (one call mentions it).

**46 new calls** (23-27 Nov, all incoming, $0.22, same model and prompt as before): 35 about an order, 11 about products or the shop.
- 6 were transfers waiting for accounts. A 14:00 check would catch 5; the sixth paid at 15:45.
- Wrong phone number: 4 calls about 3 orders, all phone or Viber. Missed courier calls: 3, which read-back wouldn't fix.
- Big items: 5. Threats to complain publicly: 2.
- Callers don't mention the sale. The calls are a sample, so don't turn counts into percentages. Transcripts are AI-made: check the recording before quoting.

**Proposed sale-week add-on (not agreed by the team):**
1. Shop collection in Ypsonas for Limassol customers, offered by staff with no new software. Target 1 in 5: Akti picked up 265 Limassol parcels 23-27 Nov, so 53 fewer (about 11 a day) is about the size of the extra pile. Saves 53 × €4.50 = €239. Uptake is an assumption, and so is Akti's output staying the same. Staff time isn't costed, and the shop staff also pack. A website button is optional (€450 if 10 hours, about 100 collections to pay back).
2. Warn both couriers before a sale. Count no benefit.
3. Promise a longer time in sales (start with 3-4 working days, check on final data). This makes the promise honest but prevents no delay, so count it separately.

Not proposed for the sale: 17:00 pickup, depot drive (€15 a day), van, or Nicosia Rapid everywhere. The first two only feed a full courier.

## Corrections suggested for draft 1 (not yet sent to Michalis)

1. **"It is getting slowly worse" isn't supported.** Lateness within each group is roughly flat (transfer 65% → 61% → 60%, card/cash on delivery 6.8% → 7.5% → 7.0%, bulky ~100%). The overall rise (17.4% → 19.9%) comes from the mix shifting toward the two always-late groups: bulky went from 1.2% to 2.5% of orders and bank transfer from 16.4% to 18.7%, about half the rise each (rough estimate). Check: October at September's group late rates = 19.8% (actual 19.9%); October at September's mix = 17.4%. November is incomplete, and its rate will likely rise as the late orders still waiting get delivered.
2. **54 orders have been stuck at "shipped" for 10 to 76 days.** The delivered-only rule leaves them out. Still all "shipped" on 18 Nov. **Updated 18 Nov after checking chats: probably delivered but never marked delivered (a record-keeping gap), not lost parcels.**
   - 10 of the 54 have a real customer chat after ordering. 7 are normal "not here yet" complaints after 2–5 days, and 2 are about bank transfers.
   - **KH-26898:** the customer wrote on 27 Oct "it came today, but it took 5 days", but the order is still "shipped".
   - No chat says the parcel is missing weeks later, which you'd expect if 54 parcels were lost.
   - Payment, channel and district mix look like the shop overall (card 33, cash on delivery 13, transfer 8; all 5 districts). Every one has a normal AK tracking number. There's no cluster pointing at one cause.
   - So this probably doesn't weaken "what is left for the courier is small". It's a smaller point: the shop doesn't know its own delivery status for about 2% of orders. Missed courier calls with no retry (about 20 chats) are a real but small courier-side cause.
   - **Updated 21 Nov:** the event log didn't settle this. The count is now 57, and at least 2 prepaid orders may really be undelivered. See "Update 21 Nov 2026" above.
3. **Option C's "153 reached" includes 30 bulky orders** that stop counting as late only because the promise changes to 3–7 days. The draft should say so.
4. **"Card or cash on delivery 7.5%" hides a split:** card 4.7% vs cash on delivery 15.1% (non-bulky). Most of the gap comes from phone and Viber entry delay, but on the website cash on delivery is still late 9.8% of the time vs 4.8% for card.
5. **76 of 226 transfer orders are retail, and 76% of those are late.** The objection that "trade customers may refuse card" doesn't apply to them.
6. **Minor:**
   - cash-on-delivery returns are 17/280 (draft: 17/288)
   - test customer has 13 orders now (draft: 8)
   - average October order is €62.6 (Eleni: €58)

## Next steps

- [ ] Decide how to deliver the corrections above to Michalis (tracked suggestions or a comment note).
- [x] Pull `/events`, measure the step times and check the stuck orders for delivery events (done 21 Nov).
- [x] Transcribe and analyse the `/calls` recordings (done 21 Nov).
- [x] Record the stuck orders, uncollected-cash question, 14:00 hours and possible double payments as assumptions or open points, since the characters can't be contacted (done 23 Nov, PDF page 5).
- [x] Make the cost and benefit analysis (done 21 Nov, see `analysis/cost_benefit.md`).
- [x] Make the first-version PDF with the Stage 1 recommendation and both process diagrams (done 23 Nov).
- [x] Turn on link sharing for the dashboard (done by 24 Nov).
- [ ] **Deadline passed 24 Nov 23:59, outcome not recorded.** Confirm whether v1 was uploaded. The task was: agree the recommendation as a team, add team names if required, test the dashboard link in a private window, and have one person upload the PDF and paste the dashboard link. Once uploaded, record who uploaded it and when.
- [ ] Compare the PDF with Michalis's draft and any team diagrams, which weren't available when it was made.
- [x] Save new data, transcribe the 46 new calls and compare old with new (done 29 Nov).
- [x] Take the final snapshot, transcribe the new calls and rerun the comparison (done 3 Dec).
- [x] Agree Stage 1 and the sale-week add-on as a team (done before the 3 Dec upload).
- [x] Build the v2 dashboard with the final data and the cost and benefit analysis (done 3 Dec).
- [x] Share the v2 dashboard (public since 3 Dec).
- [x] Save an offline copy of the v2 dashboard (done 3 Dec).
- [x] Make the GitHub repo, add the teammates and make it public (done 3 Dec).
- [x] Decide the final upload: v2 PDF, v2 dashboard link and the GitHub repo (decided 3 Dec).
- [x] Test the v2 dashboard link in a private browser window (done before the 3 Dec upload).
- [x] Upload the final submission (done by Andreas, 3 Dec, by about 17:51).
- [x] Make v2 of the PDF (`build_v2.py`) and list what changed since v1 and why (done 3 Dec, page 4). v1 unchanged.
- [x] Team names: not needed (decided 3 Dec).
- [x] Publish a full findings page with the no-extra-pay cost and benefit (done 21 Nov).
- [ ] Share the findings page with the team.
- [ ] If the van stays under discussion, state the missing route, insurance, repair and contract figures as limits, since they can't be obtained from the fictional shop.
- [x] Save a fresh data snapshot and the call transcripts (done 21 Nov, in `data/snapshot-2026-11-21/`).
- [ ] Re-measure November once its orders have been delivered.
- [x] Build the dashboard with weekly late %, late % by order type, causes and options, and save an offline copy (done 23 Nov).
- [x] Draft 1's remaining open item: team names (not needed, decided 3 Dec). The v1 PDF covers the swim-lane appendices, the 2-page recommendation and the €90 website-text assumption.

## GitHub repository (3 Dec 2026)

- **Public repo since 3 Dec:** https://github.com/andreasmestanas/kipos-late-orders. It's submitted together with the v2 PDF and the v2 dashboard link. **Teammates with write access (all accepted 3 Dec):** skoulloupa1, michael-kalli-maker, kyriakos1235.
- Before it went public, the whole history was checked for data files, keys, phones and emails (none found), and the commit email was changed to GitHub's private noreply address. This repo's git setting now uses that address, so keep it that way. Anyone who downloaded the repo before 3 Dec 13:10 should download it again.
- **It has its own git folder in `project/`,** separate from the parent `bpa347` slides repo. Commits are OK here; the parent repo still gets no commits.
- **One commit per step (1 to 9), plus small follow-up commits.** Steps 1–7 are dated when their files were last changed; earlier drafts weren't saved, so each commit holds the final version of its files. Step 8 is the v2 PDF and step 9 the offline v2 dashboard. The README's table lists all nine.
- **`data/` is ignored on purpose** (personal data). Before committing, check with `git status` that nothing from `data/` or any `.env` file shows up.
- To add later work (such as slides): `git add <files>`, `git commit -m "Step 10: ..."`, `git push`, and add a row to the README's steps table. The repo is public, so never commit anything from `data/`.

## Watch out

- The data is live: new orders appear over time and statuses change. Always note the snapshot date.
- The second courier, Nicosia Rapid, logs deliveries as **"POD received"**, not "Delivered". Count both, or you'll miss 12 delivered orders.
- Call transcripts contain customer names and phone numbers. Keep them out of git and shared pages.
- The repo root is the parent `bpa347/` folder. Checked 29 Nov: only `make_slides.py` is tracked, and `.git/info/exclude` hides everything else, including all of `project/`. So personal data is safe from git here, but **git isn't backing up the project**. That rule exists only on this Mac, so on any other copy add `project/data/` to `.gitignore` before committing.
- Nicosia Rapid uses other event names: "Collected" = handed to courier, "Out with driver" = out for delivery, "POD received" = delivered, "Failed attempt" = failed delivery.
- A few events on 16-20 Nov were entered by `admin`. The stage scripts ignore them.
- The 21 Nov, 23 Nov and 29 Nov sections above are dated records. For current numbers use "Update 3 Dec 2026".
