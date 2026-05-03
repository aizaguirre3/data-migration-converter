from collections import Counter
import pandas as pd


def summarize(issues):
    by_rule = Counter(i.rule for i in issues)
    by_column = Counter(i.column for i in issues)
    return {
        "total_issues": len(issues),
        "by_rule": dict(by_rule),
        "by_column": dict(by_column),
    }


def print_console(issues, max_rows=20, printer=print):
    s = summarize(issues)
    lines = [f"Total issues: {s['total_issues']}"]
    if s["total_issues"] == 0:
        lines.append("No issues found.")
        printer("\n".join(lines))
        return
    lines.append("By rule:")
    for rule, count in sorted(s["by_rule"].items()):
        lines.append(f"  {rule}: {count}")
    lines.append("By column:")
    for col, count in sorted(s["by_column"].items()):
        lines.append(f"  {col}: {count}")
    lines.append("")
    n_show = min(max_rows, len(issues))
    lines.append(f"First {n_show} issues:")
    for issue in issues[:n_show]:
        lines.append(
            f"  Row {issue.excel_row} {issue.column} [{issue.rule}]: {issue.message}"
        )
    printer("\n".join(lines))


def to_excel(issues, df, path_or_buffer):
    """Write a workbook with Summary, Issues, and OriginalData sheets."""
    s = summarize(issues)
    summary_rows = [{"metric": "total_issues", "value": s["total_issues"]}]
    for rule, count in s["by_rule"].items():
        summary_rows.append({"metric": f"rule:{rule}", "value": count})
    for col, count in s["by_column"].items():
        summary_rows.append({"metric": f"column:{col}", "value": count})
    summary_df = pd.DataFrame(summary_rows)

    if issues:
        issues_df = pd.DataFrame([i.to_dict() for i in issues])
    else:
        issues_df = pd.DataFrame(
            columns=["excel_row", "column", "rule", "value", "message"]
        )

    with pd.ExcelWriter(path_or_buffer, engine="openpyxl") as w:
        summary_df.to_excel(w, sheet_name="Summary", index=False)
        issues_df.to_excel(w, sheet_name="Issues", index=False)
        df.to_excel(w, sheet_name="OriginalData", index=False)
