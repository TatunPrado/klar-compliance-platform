"""
Klar Compliance Platform - Utility Helpers
Shared utility functions used across the platform.
"""
import hashlib
import json
import re
import unicodedata
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Optional


def generate_id() -> str:
    return str(uuid.uuid4())


def format_date(dt: Optional[datetime] = None, fmt: str = "%Y-%m-%d") -> str:
    if dt is None:
        dt = datetime.now()
    return dt.strftime(fmt)


def format_datetime(dt: Optional[datetime] = None) -> str:
    if dt is None:
        dt = datetime.now()
    return dt.isoformat()


def calculate_hash(content: str, algorithm: str = "sha256") -> str:
    h = hashlib.new(algorithm)
    h.update(content.encode("utf-8"))
    return h.hexdigest()


def sanitize_filename(name: str, max_length: int = 200) -> str:
    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name)
    name = re.sub(r"\s+", "_", name.strip())
    name = re.sub(r"_+", "_", name)
    name = name.strip("._")
    if len(name) > max_length:
        name = name[:max_length].rstrip("._")
    if not name:
        name = "unnamed"
    return name


def safe_json_parse(text: str, default: Any = None) -> Any:
    if default is None:
        default = {}
    if not text or not isinstance(text, str):
        return default
    try:
        return json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return default


def truncate_text(text: str, max_length: int = 500, suffix: str = "...") -> str:
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def to_dict(obj: Any) -> Any:
    if hasattr(obj, "to_dict"):
        return obj.to_dict()
    if hasattr(obj, "__dict__"):
        return {k: to_dict(v) for k, v in obj.__dict__.items() if not k.startswith("_")}
    if isinstance(obj, list):
        return [to_dict(item) for item in obj]
    if isinstance(obj, dict):
        return {k: to_dict(v) for k, v in obj.items()}
    if isinstance(obj, (datetime,)):
        return obj.isoformat()
    return obj


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def safe_write_json(path: Path, data: Any) -> None:
    ensure_dir(path.parent)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)


def safe_read_json(path: Path, default: Any = None) -> Any:
    if default is None:
        default = {}
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return default


def risk_score(probabilidad: float, impacto: float) -> float:
    return round(probabilidad * impacto, 2)


def risk_priority(score: float) -> str:
    if score >= 12:
        return "critico"
    if score >= 8:
        return "alto"
    if score >= 4:
        return "medio"
    return "bajo"


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_]+", "-", text)
    text = re.sub(r"-+", "-", text)
    return text.strip("-")
