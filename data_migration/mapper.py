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


_YN_TRUE = {"y", "yes", "true", "t", "1"}
_YN_FALSE = {"n", "no", "false", "f", "0"}


def _yn_to_bool(v):
    if pd.isna(v):
        return v
    s = str(v).strip().lower()
    if s in _YN_TRUE:
        return True
    if s in _YN_FALSE:
        return False
    return v


TRANSFORMS = {
    "strip": _strip,
    "upper": _upper,
    "lower": _lower,
    "title": _title,
    "phone_clean": _phone_clean,
    "date_iso": _date_iso,
    "to_int": _to_int,
    "yn_to_bool": _yn_to_bool,
}


def list_transforms():
    return list(TRANSFORMS.keys())


def apply_schema(df, schema):
    """
    schema: { target_col: "src_col" }  or
            { target_col: {"source": "src_col", "transform": "strip", "default": ""} }

    `transform` accepts either a single name (e.g. "strip") or a list of names
    applied left-to-right (e.g. ["strip", "upper"]).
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
            transforms = [transform] if isinstance(transform, str) else list(transform)
            for t in transforms:
                if t not in TRANSFORMS:
                    raise TransformError(f"Unknown transform: {t}")
                col = col.map(TRANSFORMS[t])
        out[target] = col
    return out
