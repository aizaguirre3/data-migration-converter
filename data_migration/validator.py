import re
from dataclasses import dataclass
import pandas as pd


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\+?[\d\s\-\(\)]{7,}$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


@dataclass
class Issue:
    excel_row: int
    column: str
    rule: str
    value: object
    message: str

    def to_dict(self):
        val = "" if pd.isna(self.value) else str(self.value)
        return {
            "excel_row": self.excel_row,
            "column": self.column,
            "rule": self.rule,
            "value": val,
            "message": self.message,
        }


def _is_blank(v):
    if pd.isna(v):
        return True
    if isinstance(v, str) and v.strip() == "":
        return True
    return False


def _as_str(v):
    """Coerce a value to a clean string.

    Pandas will promote integer-like columns to float64 when any cell is NaN
    (CSV roundtrip side effect). This strips a trailing `.0` so regex checks
    on phone, ID, or other numeric-looking string fields don't false-positive.
    """
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _check_required(row, col, value):
    if _is_blank(value):
        return Issue(row, col, "required", value, f"{col} is required")
    return None


def _check_email(row, col, value):
    if _is_blank(value):
        return None
    if not EMAIL_RE.match(_as_str(value)):
        return Issue(row, col, "email", value, f"{col} is not a valid email")
    return None


def _check_phone(row, col, value):
    if _is_blank(value):
        return None
    if not PHONE_RE.match(_as_str(value)):
        return Issue(row, col, "phone", value, f"{col} is not a valid phone")
    return None


def _check_date(row, col, value):
    if _is_blank(value):
        return None
    if not ISO_DATE_RE.match(_as_str(value)):
        return Issue(row, col, "date", value, f"{col} is not ISO date (YYYY-MM-DD)")
    return None


def _check_allowed(row, col, value, allowed):
    if _is_blank(value):
        return None
    if value not in allowed:
        return Issue(
            row, col, "allowed_values", value,
            f"{col}={value!r} not in allowed values {allowed}",
        )
    return None


def _check_max_length(row, col, value, max_len):
    if pd.isna(value):
        return None
    if len(_as_str(value)) > max_len:
        return Issue(
            row, col, "max_length", value,
            f"{col} exceeds max length {max_len}",
        )
    return None


def validate(df, rules):
    """
    rules: list of dicts. Examples:
        {"column": "email", "rule": "email"}
        {"column": "status", "rule": "allowed_values", "values": ["A", "B"]}
        {"column": "name", "rule": "max_length", "max": 50}
    Excel-style row numbers: header is row 1, first data row is row 2.
    """
    issues = []
    for i, (_, row) in enumerate(df.iterrows()):
        excel_row = i + 2
        for rule_def in rules:
            col = rule_def["column"]
            rule = rule_def["rule"]
            if col not in df.columns:
                continue
            value = row[col]
            issue = None
            if rule == "required":
                issue = _check_required(excel_row, col, value)
            elif rule == "email":
                issue = _check_email(excel_row, col, value)
            elif rule == "phone":
                issue = _check_phone(excel_row, col, value)
            elif rule == "date":
                issue = _check_date(excel_row, col, value)
            elif rule == "allowed_values":
                issue = _check_allowed(excel_row, col, value, rule_def.get("values", []))
            elif rule == "max_length":
                issue = _check_max_length(excel_row, col, value, rule_def.get("max", 0))
            if issue is not None:
                issues.append(issue)
    return issues
