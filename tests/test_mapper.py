import pandas as pd
import pytest

from data_migration.mapper import apply_schema, list_transforms, TransformError


def test_basic_rename():
    df = pd.DataFrame({"first_name": ["Alice"], "yrs": [30]})
    out = apply_schema(df, {"name": "first_name", "age": "yrs"})
    assert list(out.columns) == ["name", "age"]
    assert out["name"].tolist() == ["Alice"]
    assert out["age"].tolist() == [30]


def test_strip_transform():
    df = pd.DataFrame({"name": ["  Alice  ", " Bob"]})
    out = apply_schema(df, {"name": {"source": "name", "transform": "strip"}})
    assert out["name"].tolist() == ["Alice", "Bob"]


def test_upper_transform():
    df = pd.DataFrame({"code": ["abc", "xyz"]})
    out = apply_schema(df, {"code": {"source": "code", "transform": "upper"}})
    assert out["code"].tolist() == ["ABC", "XYZ"]


def test_lower_transform():
    df = pd.DataFrame({"email": ["A@B.COM", "X@Y.COM"]})
    out = apply_schema(df, {"email": {"source": "email", "transform": "lower"}})
    assert out["email"].tolist() == ["a@b.com", "x@y.com"]


def test_phone_clean_transform():
    df = pd.DataFrame({"phone": ["(555) 123-4567", "+1 800-555-0199"]})
    out = apply_schema(df, {"phone": {"source": "phone", "transform": "phone_clean"}})
    assert out["phone"].tolist() == ["5551234567", "18005550199"]


def test_date_iso_transform():
    df = pd.DataFrame({"dob": ["12/31/1990", "2020-01-15"]})
    out = apply_schema(df, {"dob": {"source": "dob", "transform": "date_iso"}})
    assert out["dob"].tolist() == ["1990-12-31", "2020-01-15"]


def test_to_int_transform():
    df = pd.DataFrame({"qty": ["100", "42.0", "7"]})
    out = apply_schema(df, {"qty": {"source": "qty", "transform": "to_int"}})
    assert out["qty"].tolist() == [100, 42, 7]


def test_default_when_source_missing():
    df = pd.DataFrame({"name": ["Alice", "Bob"]})
    out = apply_schema(df, {"status": {"source": "missing_col", "default": "ACTIVE"}})
    assert out["status"].tolist() == ["ACTIVE", "ACTIVE"]


def test_unknown_transform_raises():
    df = pd.DataFrame({"x": [1]})
    with pytest.raises(TransformError):
        apply_schema(df, {"x": {"source": "x", "transform": "no_such_transform"}})


def test_list_transforms_includes_all():
    expected = {
        "strip", "upper", "lower", "title",
        "phone_clean", "date_iso", "to_int", "yn_to_bool",
    }
    assert expected.issubset(set(list_transforms()))


def test_yn_to_bool_transform():
    df = pd.DataFrame({"on_call": ["Y", "n", "yes", "0", "true", "FALSE"]})
    out = apply_schema(df, {"on_call": {"source": "on_call", "transform": "yn_to_bool"}})
    assert out["on_call"].tolist() == [True, False, True, False, True, False]


def test_chained_transforms_apply_in_order():
    df = pd.DataFrame({"code": ["  card  ", " ORTHO", "peds "]})
    out = apply_schema(df, {"code": {"source": "code", "transform": ["strip", "upper"]}})
    assert out["code"].tolist() == ["CARD", "ORTHO", "PEDS"]


def test_chained_transforms_validate_each_step():
    df = pd.DataFrame({"x": ["abc"]})
    with pytest.raises(TransformError):
        apply_schema(df, {"x": {"source": "x", "transform": ["strip", "no_such"]}})
