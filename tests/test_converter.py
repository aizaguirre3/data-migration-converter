import json
from pathlib import Path

import pandas as pd
import pytest

from data_migration.converter import load_file, UnsupportedFormatError, list_formats


def _df():
    return pd.DataFrame({"name": ["Alice", "Bob"], "age": [30, 25]})


def test_load_csv(tmp_path):
    p = tmp_path / "x.csv"
    _df().to_csv(p, index=False)
    out = load_file(p)
    assert list(out.columns) == ["name", "age"]
    assert len(out) == 2


def test_load_excel(tmp_path):
    p = tmp_path / "x.xlsx"
    _df().to_excel(p, index=False)
    out = load_file(p)
    assert list(out.columns) == ["name", "age"]
    assert out["name"].tolist() == ["Alice", "Bob"]


def test_load_json(tmp_path):
    p = tmp_path / "x.json"
    p.write_text(json.dumps([{"name": "Alice", "age": 30}, {"name": "Bob", "age": 25}]))
    out = load_file(p)
    assert set(out.columns) == {"name", "age"}
    assert len(out) == 2


def test_load_xml(tmp_path):
    p = tmp_path / "x.xml"
    p.write_text(
        "<?xml version='1.0' encoding='utf-8'?><data>"
        "<row><name>Alice</name><age>30</age></row>"
        "<row><name>Bob</name><age>25</age></row>"
        "</data>"
    )
    out = load_file(p)
    assert set(out.columns) == {"name", "age"}
    assert len(out) == 2


def test_unsupported_extension_raises(tmp_path):
    p = tmp_path / "x.txt"
    p.write_text("hello")
    with pytest.raises(UnsupportedFormatError):
        load_file(p)


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_file(tmp_path / "nope.csv")


def test_list_formats_includes_core():
    fmts = list_formats()
    for f in ("csv", "xlsx", "json", "xml"):
        assert f in fmts
