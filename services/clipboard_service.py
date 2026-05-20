from __future__ import annotations

import pyperclip

from utils.validators import require_text


def copy_to_clipboard(text: str) -> None:
    clean_text = require_text(text, "A evolução médica")
    pyperclip.copy(clean_text)
