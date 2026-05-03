import pandas as pd

from data_migration.validator import validate


def test_required_flags_missing():
    df = pd.DataFrame({"name": ["Alice", None, "Carol"]})
    issues = validate(df, [{"column": "name", "rule": "required"}])
    assert len(issues) == 1
    assert issues[0].rule == "required"
    assert issues[0].excel_row == 3  # data row index 1 -> excel row 3


def test_required_flags_empty_string():
    df = pd.DataFrame({"name": ["Alice", "   ", "Carol"]})
    issues = validate(df, [{"column": "name", "rule": "required"}])
    assert len(issues) == 1
    assert issues[0].excel_row == 3


def test_email_invalid():
    df = pd.DataFrame({"email": ["a@b.com", "not-an-email", "c@d.org"]})
    issues = validate(df, [{"column": "email", "rule": "email"}])
    assert len(issues) == 1
    assert issues[0].rule == "email"
    assert issues[0].excel_row == 3


def test_phone_invalid():
    df = pd.DataFrame({"phone": ["555-123-4567", "abc", "(800) 555-0199"]})
    issues = validate(df, [{"column": "phone", "rule": "phone"}])
    assert len(issues) == 1
    assert issues[0].rule == "phone"


def test_date_invalid():
    df = pd.DataFrame({"dob": ["1990-12-31", "12/31/1990", "2020-01-15"]})
    issues = validate(df, [{"column": "dob", "rule": "date"}])
    assert len(issues) == 1
    assert issues[0].rule == "date"
    assert issues[0].excel_row == 3


def test_allowed_values_flags():
    df = pd.DataFrame({"status": ["A", "Z", "B"]})
    issues = validate(df, [{"column": "status", "rule": "allowed_values", "values": ["A", "B"]}])
    assert len(issues) == 1
    assert issues[0].rule == "allowed_values"
    assert issues[0].excel_row == 3


def test_max_length_flags():
    df = pd.DataFrame({"name": ["Al", "X" * 100, "Bo"]})
    issues = validate(df, [{"column": "name", "rule": "max_length", "max": 10}])
    assert len(issues) == 1
    assert issues[0].rule == "max_length"


def test_excel_row_numbers_match_first_data_row():
    df = pd.DataFrame({"email": ["bad-one"]})
    issues = validate(df, [{"column": "email", "rule": "email"}])
    assert len(issues) == 1
    assert issues[0].excel_row == 2  # first data row is excel row 2


def test_phone_accepts_float_after_csv_roundtrip():
    """Pandas promotes int columns with NaN to float64 (e.g., 5551234567.0).
    The validator should still accept these as phones.
    """
    df = pd.DataFrame({"phone": [5551234567.0, 18005550199.0]})
    issues = validate(df, [{"column": "phone", "rule": "phone"}])
    assert issues == []


def test_multiple_rules_combine():
    df = pd.DataFrame({"name": [None, "Alice"], "email": ["a@b.com", "bad"]})
    issues = validate(
        df,
        [
            {"column": "name", "rule": "required"},
            {"column": "email", "rule": "email"},
        ],
    )
    assert len(issues) == 2
    rules = {i.rule for i in issues}
    assert rules == {"required", "email"}
