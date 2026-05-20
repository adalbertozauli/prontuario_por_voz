from __future__ import annotations

import os


def get_openai_api_key() -> str:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise ValueError(
            "A chave da OpenAI não foi encontrada. Configure OPENAI_API_KEY no arquivo .env."
        )
    return api_key


def require_text(text: str, field_name: str) -> str:
    clean_text = text.strip()
    if not clean_text:
        raise ValueError(f"{field_name} está vazio.")
    return clean_text
