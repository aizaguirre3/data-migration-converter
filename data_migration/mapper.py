import re
import pandas as pd


class TransformError(Exception):
    pass


def _strip(v):
    return v.strip() if isinstance(v, str) else v


def _upper(v):
    return v.upper() if isinstance(v, str) else v


def _lower(v):
    return v.lower() if isinstance(v, str) else v


def _title(v):
    return v.title() if isinstance(v, str) else v


def _phone_clean(v):
    if pd.isna(v):
        return v
    return re.sub(r"\D", "", str(v))


def _date_iso(v):
    if pd.isna(v):
        return v
    parsed = pd.to_datetime(v, errors="coerce")
    if pd.isna(parsed):
        return v
    return parsed.strftime("%Y-%m-%d")


def _to_int(v):
    if pd.isna(v):
        return v
    try:
        return int(float(v))
    except (ValueError, TypeError):
        raise TransformError(f"Cannot convert {v!r} to int")


TRANSFORMS = {
    "strip": _strip,
    "upper": _upper,
    "lower": _lower,
    "title": _title,
    "phone_clean": _phone_clean,
    "date_iso": _date_iso,
    "to_int": _to_int,
}


def list_transforms():
    return list(TRANSFORMS.keys())


def apply_schema(df, schema):
    """
    schema: { target_col: "src_col" }  or
            { target_col: {"source": "src_col", "transform": "strip", "default": ""} }
    """
    out = pd.DataFrame()
    for target, spec in schema.items():
        if isinstance(spec, str):
            spec = {"source": spec}
        source = spec.get("source")
        default = spec.get("default", None)
        transform = spec.get("transform")

        if source and source in df.columns:
            col = df[source].copy()
        else:
            col = pd.Series([default] * len(df))

        if transform:
            if transform not in TRANSFORMS:
                raise TransformError(f"Unknown transform: {transform}")
            col = col.map(TRANSFORMS[transform])
        out[target] = col
    return out
