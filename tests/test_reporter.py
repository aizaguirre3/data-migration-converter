from io import BytesIO

import pandas as pd
from openpyxl import load_workbook

from data_migration.reporter import print_console, summarize, to_excel
from data_migration.validator import Issue


def _issues():
    return [
        Issue(2, "name", "required", None, "name is required"),
        Issue(3, "email", "email", "bad", "email is not a valid email"),
        Issue(4, "name", "max_length", "X" * 60, "name exceeds max length 50"),
    ]


def test_summarize_counts():
    s = summarize(_issues())
    assert s["total_issues"] == 3
    assert s["by_rule"]["required"] == 1
    assert s["by_column"]["name"] == 2


def test_console_no_issues_says_none(capsys):
    captured = []
    print_console([], printer=captured.append)
    out = "\n".join(captured)
    assert "No issues" in out


def test_console_with_issues_lists_counts():
    captured = []
    print_console(_issues(), printer=captured.append)
    out = "\n".join(captured)
    assert "Total issues: 3" in out
    assert "required" in out
    assert "Row 2" in out


def test_excel_report_three_sheets(tmp_path):
    df = pd.DataFrame({"name": ["Alice"], "email": ["a@b.com"]})
    out = tmp_path / "report.xlsx"
    to_excel(_issues(), df, out)
    wb = load_workbook(out)
    assert set(wb.sheetnames) == {"Summary", "Issues", "OriginalData"}


def test_excel_report_summary_total(tmp_path):
    df = pd.DataFrame({"name": ["Alice"]})
    out = tmp_path / "report.xlsx"
    to_excel(_issues(), df, out)
    summary = pd.read_excel(out, sheet_name="Summary")
    total_row = summary[summary["metric"] == "total_issues"]
    assert int(total_row["value"].iloc[0]) == 3
