import json
import sys
from io import BytesIO
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from data_migration.converter import load_file, list_formats
from data_migration.mapper import apply_schema, list_transforms
from data_migration.validator import validate
from data_migration.reporter import summarize, to_excel


st.set_page_config(page_title="Data Migration Converter", layout="wide")
st.title("Data Migration Converter")
st.caption("Load → Map → Validate → Report. Supports CSV, Excel, JSON, XML.")

with st.sidebar:
    st.header("1. Upload data")
    upload = st.file_uploader(
        "Choose a CSV, Excel, JSON, or XML file",
        type=["csv", "xlsx", "xls", "json", "xml"],
    )
    st.markdown("**Supported formats:** " + ", ".join(list_formats()))
    st.markdown("**Transforms:** " + ", ".join(list_transforms()))

if upload is None:
    st.info("Upload a file in the sidebar to begin.")
    st.stop()

suffix = Path(upload.name).suffix
tmp_path = Path(f"/tmp/_dmc_upload{suffix}")
tmp_path.write_bytes(upload.getvalue())
df = load_file(tmp_path)

st.subheader("Preview")
st.dataframe(df.head(50), use_container_width=True)
st.caption(f"{len(df)} rows × {len(df.columns)} columns")

tab_schema, tab_rules, tab_run = st.tabs(["Schema builder", "Validation rules", "Run"])

with tab_schema:
    st.markdown("Define how each target column maps from a source column, with an optional transform.")
    n_targets = st.number_input("Number of target columns", min_value=1, max_value=30, value=3)
    schema = {}
    cols = list(df.columns)
    for i in range(int(n_targets)):
        c1, c2, c3, c4 = st.columns([2, 2, 2, 2])
        with c1:
            target = st.text_input(f"Target #{i+1}", key=f"t_{i}", value=cols[i] if i < len(cols) else "")
        with c2:
            source = st.selectbox(f"Source #{i+1}", options=["(none)"] + cols, key=f"s_{i}", index=(i + 1) if i < len(cols) else 0)
        with c3:
            transform = st.selectbox(f"Transform #{i+1}", options=["(none)"] + list_transforms(), key=f"x_{i}")
        with c4:
            default = st.text_input(f"Default #{i+1}", key=f"d_{i}", value="")
        if target:
            spec = {}
            if source != "(none)":
                spec["source"] = source
            if transform != "(none)":
                spec["transform"] = transform
            if default != "":
                spec["default"] = default
            schema[target] = spec or {"source": target}
    st.code(json.dumps(schema, indent=2), language="json")

with tab_rules:
    st.markdown("Add per-column validation rules.")
    n_rules = st.number_input("Number of rules", min_value=0, max_value=30, value=2)
    rules = []
    rule_types = ["required", "email", "phone", "date", "allowed_values", "max_length"]
    for i in range(int(n_rules)):
        c1, c2, c3 = st.columns([2, 2, 3])
        with c1:
            col = st.selectbox(f"Column #{i+1}", options=cols, key=f"rc_{i}")
        with c2:
            rule = st.selectbox(f"Rule #{i+1}", options=rule_types, key=f"rr_{i}")
        with c3:
            extra = ""
            if rule == "allowed_values":
                extra = st.text_input(f"Allowed (comma-sep) #{i+1}", key=f"rv_{i}")
            elif rule == "max_length":
                extra = st.number_input(f"Max length #{i+1}", min_value=1, max_value=10000, value=50, key=f"rm_{i}")
        item = {"column": col, "rule": rule}
        if rule == "allowed_values" and extra:
            item["values"] = [v.strip() for v in str(extra).split(",") if v.strip()]
        if rule == "max_length":
            item["max"] = int(extra) if extra else 50
        rules.append(item)
    st.code(json.dumps(rules, indent=2), language="json")

with tab_run:
    st.markdown("Apply schema, run validation, download results.")
    if st.button("Run", type="primary"):
        try:
            mapped = apply_schema(df, schema) if schema else df.copy()
        except Exception as e:
            st.error(f"Mapping failed: {e}")
            st.stop()

        st.markdown("**Mapped output**")
        st.dataframe(mapped.head(50), use_container_width=True)

        issues = validate(mapped, rules) if rules else []
        s = summarize(issues)

        m1, m2, m3 = st.columns(3)
        m1.metric("Rows", len(mapped))
        m2.metric("Columns", len(mapped.columns))
        m3.metric("Issues", s["total_issues"])

        if issues:
            st.markdown("**Issues**")
            issues_df = pd.DataFrame([i.to_dict() for i in issues])
            st.dataframe(issues_df, use_container_width=True)
        else:
            st.success("No validation issues found.")

        csv_buf = mapped.to_csv(index=False).encode("utf-8")
        st.download_button("Download mapped CSV", csv_buf, "mapped.csv", "text/csv")

        xlsx_buf = BytesIO()
        to_excel(issues, mapped, xlsx_buf)
        st.download_button(
            "Download report (xlsx)",
            xlsx_buf.getvalue(),
            "report.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
