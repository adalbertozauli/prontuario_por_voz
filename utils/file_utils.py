from __future__ import annotations

from pathlib import Path
import sys
from uuid import uuid4


if getattr(sys, "frozen", False):
    PROJECT_ROOT = Path(sys.executable).resolve().parent
else:
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEMP_DIR = PROJECT_ROOT / "temp"


def ensure_temp_dir() -> Path:
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    return TEMP_DIR


def new_temp_wav_path() -> Path:
    ensure_temp_dir()
    return TEMP_DIR / f"gravacao_{uuid4().hex}.wav"


def remove_file_if_exists(path: Path | str | None) -> None:
    if not path:
        return

    file_path = Path(path)
    if file_path.exists() and file_path.is_file():
        file_path.unlink()
