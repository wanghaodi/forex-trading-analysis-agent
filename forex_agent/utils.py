from __future__ import annotations

from pathlib import Path
from datetime import datetime


def ensure_outputs_dir() -> Path:
    out = Path("outputs")
    out.mkdir(exist_ok=True)
    return out


def slugify(text: str) -> str:
    return "".join(c.lower() if c.isalnum() else "-" for c in text).strip("-")


def report_filename(symbol: str) -> str:
    return f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{slugify(symbol)}_analysis.md"
