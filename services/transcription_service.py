from __future__ import annotations

from pathlib import Path
import os

from openai import OpenAI, OpenAIError

from utils.validators import get_openai_api_key


class TranscriptionService:
    def __init__(self) -> None:
        self.client = OpenAI(api_key=get_openai_api_key())

    def transcribe(self, audio_path: Path) -> str:
        model = os.getenv("OPENAI_TRANSCRIPTION_MODEL", "whisper-1").strip() or "whisper-1"

        try:
            with audio_path.open("rb") as audio_file:
                result = self.client.audio.transcriptions.create(
                    model=model,
                    file=audio_file,
                    language="pt",
                    response_format="text",
                )
        except OpenAIError as exc:
            raise RuntimeError(
                "Não foi possível transcrever o áudio. Verifique sua internet, a chave da OpenAI "
                "e tente novamente."
            ) from exc
        except OSError as exc:
            raise RuntimeError("Não foi possível abrir o arquivo de áudio gravado.") from exc

        return str(result).strip()
