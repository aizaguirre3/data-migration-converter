# QGenda Schedule Import — sample mapping (v1)

A realistic healthcare-scheduling sample for the Data Migration Converter, modeled after a [QGenda](https://www.qgenda.com)-style provider schedule export. QGenda is a physician scheduling and on-call management platform used by hospitals and large group practices; this sample shows how the converter would normalize a raw QGenda-flavored CSV into a clean target schema and validate it against domain rules.

## What this demonstrates

A real provider-schedule export is messier than a textbook ETL exercise:

- **NPIs** (10-digit National Provider Identifier) sometimes arrive formatted with dashes (`123-456-7890`) and need to be stripped to digits.
- **Department codes** come in mixed case with stray whitespace (`card`, `  Cardiology `).
- **Shift dates** mix ISO, US, and `DD-Mon-YYYY` formats in the same export.
- **Shift types** drift between `DAY`, `Day`, `day`, plus the occasional `BACKUP` that needs a human review.
- **On-call flags** arrive as `Y`/`N`/`y`/`n`/`1`/`0` and need to be coerced to a real boolean for downstream use.
- Some rows are simply incomplete (missing NPI for a new hire, unparseable date) and need to be flagged rather than silently dropped.

## Files

| File | Purpose |
|---|---|
| `qgenda_export_raw.csv` | 13 rows of synthetic raw data — providers, departments, shifts, on-call rotations, with realistic dirt baked in |
| `qgenda_schema.json` | Maps the 12 raw columns to a clean target schema; uses **chained transforms** (e.g., `["strip", "upper"]`) and the `yn_to_bool` transform on the on-call flag |
| `qgenda_rules.json` | Validation rules tailored to the domain: NPI required + max 10 chars, allowed credentials (MD/DO/NP/PA/DPM/DDS), allowed shift types (DAY/EVENING/NIGHT/CALL), shift_date in ISO format |

## Run it

From the repo root, with the venv active:

```bash
# Convert raw QGenda export to clean target schema
python -m cli.main convert \
  samples/qgenda_schedule_import_v1/qgenda_export_raw.csv \
  /tmp/qgenda_clean.csv \
  --schema samples/qgenda_schedule_import_v1/qgenda_schema.json

# Validate the cleaned output against domain rules,
# producing an Excel report with Summary / Issues / OriginalData sheets
python -m cli.main validate \
  /tmp/qgenda_clean.csv \
  --rules samples/qgenda_schedule_import_v1/qgenda_rules.json \
  --report /tmp/qgenda_report.xlsx
```

## Expected validation issues

Three rows in the sample are intentionally problematic so you can see the validator catching real-world cases:

1. **Row 12** — `shift_type = "BACKUP"` is not in the allowed set `{DAY, EVENING, NIGHT, CALL}`. Many real QGenda deployments use `BACKUP` as a shadow shift; this gets flagged so the integrator can decide whether to map it to `CALL` or add it to the allowed set.
2. **Row 13** — `shift_date = "bad-date"` doesn't parse as a date. Caught by the `date` rule.
3. **Row 14** — `npi` is missing for a new hire whose NPI hasn't been issued yet. Caught by the `required` rule.

## Target schema reference

| Target column | Source column | Transform | Notes |
|---|---|---|---|
| `npi` | ProviderNPI | `phone_clean` | Strips dashes/spaces to leave a 10-digit string |
| `provider_name` | ProviderName | `strip` | Kept as `LAST, FIRST MI` per healthcare convention |
| `credentials` | Credentials | `strip` → `upper` | Chained transforms |
| `department_code` | DeptCode | `strip` → `upper` | |
| `department_name` | DeptName | `strip` → `title` | |
| `shift_date` | ShiftDate | `date_iso` | Handles ISO, US, `DD-Mon-YYYY` |
| `shift_start` | ShiftStart | `strip` | Time as string (passthrough) |
| `shift_end` | ShiftEnd | `strip` | |
| `shift_type` | ShiftType | `strip` → `upper` | |
| `on_call` | OnCall | `yn_to_bool` | Y/N/1/0 → True/False |
| `location_code` | LocationCode | `strip` → `upper` | |
| `notes` | Notes | `strip` (default `""`) | |
