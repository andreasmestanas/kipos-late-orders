# Analysis scripts

These scripts use the saved 21 Nov data in `data/snapshot-2026-11-21/`. They use Python's standard library, make no network calls and need no API keys.

Run these from the `project` folder:

```sh
python3 -B -I analysis/scripts/plan_model/cba.py
python3 -B -I analysis/scripts/late_costs.py data/snapshot-2026-11-21 data/snapshot-2026-11-21/calls/transcripts.jsonl /tmp/late_order_costs.csv
python3 -B -I analysis/scripts/lead_analysis.py data/snapshot-2026-11-21 /tmp/lead_chart_data.json
```

- `plan_model/cba.py` estimates what each fix prevents and costs. It rewrites `plan_model/cba.json`.
- `late_costs.py` prices each late order. Its last argument is where to write the results.
- `lead_analysis.py` splits late orders by cause and checks the 17:00 pickup.
- The other files in `plan_model/` are the second analyst's working checks. `final.py` and any 13:00 results are superseded, so use `../second_analysis_findings.md` for the final figures.

To use newer data, save a new snapshot and change the folder name in these commands, in `plan_model/base.py`, and in `plan_model/cba.py`.

Run the working checks from inside `plan_model`, for example `cd analysis/scripts/plan_model && python3 -B -I r2.py`.
