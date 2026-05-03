from pathlib import Path
import pandas as pd


class UnsupportedFormatError(Exception):
    pass


SUPPORTED_FORMATS = ("csv", "xlsx", "xls", "json", "xml")


def load_file(path):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"File not found: {path}")
    ext = p.suffix.lower().lstrip(".")
    if ext == "csv":
        return pd.read_csv(p)
    if ext in ("xlsx", "xls"):
        return pd.read_excel(p)
    if ext == "json":
        return pd.read_json(p)
    if ext == "xml":
        return pd.read_xml(p)
    raise UnsupportedFormatError(f"Unsupported format: .{ext}")


def list_formats():
    return list(SUPPORTED_FORMATS)
