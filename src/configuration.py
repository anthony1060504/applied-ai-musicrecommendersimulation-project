"""Read project credentials without caching or exposing their values in errors."""

import os
import tomllib
from pathlib import Path


def read_local_settings(path: Path | None = None) -> dict:
    path = path or Path(__file__).resolve().parents[1] / ".streamlit" / "secrets.toml"
    try:
        # utf-8-sig also accepts files saved with a Windows UTF-8 BOM.
        return tomllib.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeError, tomllib.TOMLDecodeError):
        raise ValueError("The project secrets file could not be read. Check its TOML formatting and permissions.") from None


def usable_key(value: object) -> str:
    if not isinstance(value, str):
        return ""
    value = value.strip()
    return "" if value == "YOUR_GOOGLE_AI_STUDIO_KEY" else value


def project_key(settings: dict) -> str:
    return usable_key(os.getenv("GEMINI_API_KEY")) or usable_key(settings.get("GEMINI_API_KEY"))
