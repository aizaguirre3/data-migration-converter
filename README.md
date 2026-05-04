# Data Migration Converter

[![CI](https://github.com/aizaguirre3/data-migration-converter/actions/workflows/ci.yml/badge.svg)](https://github.com/aizaguirre3/data-migration-converter/actions/workflows/ci.yml)

A small toolkit for the unglamorous middle of every data migration: load a messy file, remap it to a clean schema, validate it against rules, and produce a report a stakeholder can actually read.

Supports **CSV, Excel, JSON, and XML** as input. Includes a **CLI**, a **Streamlit UI**, and a Python API.

## Why this exists

Real migrations rarely fail at the database layer — they fail because somebody's source file has stray whitespace, mixed-case statuses, U.S.-formatted dates, and one row with a missing required field hidden 4,000 rows in. This tool is the boring layer that catches those before they hit production.

## Quickstart

```bash
git clone https://github.com/aizaguirre3/data-migration-converter.git
cd data-migration-converter
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

### CLI

```bash
# List supported formats and transforms
python -m cli.main formats

# Convert + remap a file
python -m cli.main convert samples/customers_legacy.csv out.csv --schema samples/schema.json

# Validate and produce a multi-sheet Excel report
python -m cli.main validate out.csv --rules samples/rules.json --report report.xlsx
```

### Streamlit

```bash
streamlit run streamlit_app/app.py
```

Upload a file, build a schema visually, add validation rules, run, and download both the mapped output and a multi-sheet Excel report.

## Architecture

```
data_migration/
├── converter.py   # load_file() — auto-detects CSV / Excel / JSON / XML
├── mapper.py      # apply_schema() with 7 transforms
├── validator.py   # row-level rules; Excel-style row numbers in issues
└── reporter.py    # console summary + multi-sheet Excel report
```

**Built-in transforms:** `strip`, `upper`, `lower`, `title`, `phone_clean`, `date_iso`, `to_int`, `yn_to_bool`. Transforms can be chained: `"transform": ["strip", "upper"]`.

**Built-in validation rules:** `required`, `email`, `phone`, `date`, `allowed_values`, `max_length`.

## Healthcare scheduling example: QGenda-flavored import

A realistic domain sample lives at [`samples/qgenda_schedule_import_v1/`](samples/qgenda_schedule_import_v1/) — modeled after a [QGenda](https://www.qgenda.com)-style provider schedule export with NPIs, departments, shift types, and on-call rotations. It exercises chained transforms, the `yn_to_bool` boolean coercion, mixed-format date parsing, and domain-specific validation (allowed shift types, NPI length). See the [folder README](samples/qgenda_schedule_import_v1/README.md) for the full walkthrough.

## Schema format

A schema is a JSON object mapping target columns to a source column and optional transform/default:

```json
{
  "email": {"source": "EmailAddr", "transform": "lower"},
  "phone": {"source": "PhoneNumber", "transform": "phone_clean"},
  "status": {"source": "Status", "transform": "upper", "default": "ACTIVE"}
}
```

The shorthand `{"target": "source"}` works for plain renames.

## Rules format

A rules file is a JSON list:

```json
[
  {"column": "email", "rule": "email"},
  {"column": "status", "rule": "allowed_values", "values": ["ACTIVE", "INACTIVE"]},
  {"column": "name", "rule": "max_length", "max": 50}
]
```

Issues report **Excel-style row numbers** (header is row 1, first data row is row 2) so you can paste a row number into Excel and jump directly to the offender.

## Project layout

```
data-migration-converter/
├── data_migration/        # core library
├── cli/                   # Click CLI
├── streamlit_app/         # Streamlit UI
├── tests/                 # 35 unit tests
├── samples/               # example CSV + schema.json + rules.json
│   └── qgenda_schedule_import_v1/  # healthcare scheduling sample
├── .github/workflows/     # CI: pytest on Python 3.11 and 3.12
├── conftest.py
├── requirements.txt
└── README.md
```

## Development

```bash
.venv/bin/pytest -q
```

Tests run on Python 3.11 and 3.12 in CI on every push.

## License

MIT
