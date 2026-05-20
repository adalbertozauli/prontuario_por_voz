from __future__ import annotations

from pathlib import Path
from threading import Lock
import wave

import sounddevice as sd

from utils.file_utils import new_temp_wav_path


class AudioRecorder:
    def __init__(self, samplerate: int = 16_000, channels: int = 1) -> None:
        self.samplerate = samplerate
        self.channels = channels
        self._stream: sd.RawInputStream | None = None
        self._frames: list[bytes] = []
        self._lock = Lock()
        self._is_recording = False

    @property
    def is_recording(self) -> bool:
        return self._is_recording

    def start(self) -> None:
        if self._is_recording:
            return

        self._frames = []

        try:
            self._stream = sd.RawInputStream(
                samplerate=self.samplerate,
                channels=self.channels,
                dtype="int16",
                callback=self._callback,
            )
            self._stream.start()
        except Exception as exc:
            self._stream = None
            raise RuntimeError(
                "Não foi possível acessar o microfone. Verifique se há um microfone conectado "
                "e se o Windows permitiu o uso pelo aplicativo."
            ) from exc

        self._is_recording = True

    def stop_and_save(self) -> Path:
        if not self._is_recording:
            raise RuntimeError("Nenhuma gravação está em andamento.")

        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        self._is_recording = False

        with self._lock:
            frames = list(self._frames)

        if not frames:
            raise RuntimeError("Nenhum áudio foi capturado. Tente gravar novamente.")

        wav_path = new_temp_wav_path()
        with wave.open(str(wav_path), "wb") as wav_file:
            wav_file.setnchannels(self.channels)
            wav_file.setsampwidth(2)
            wav_file.setframerate(self.samplerate)
            wav_file.writeframes(b"".join(frames))

        return wav_path

    def discard(self) -> None:
        if self._stream is not None:
            self._stream.stop()
            self._stream.close()
            self._stream = None

        self._is_recording = False
        with self._lock:
            self._frames = []

    def _callback(self, indata, frames: int, time, status) -> None:
        if status:
            return

        with self._lock:
            self._frames.append(bytes(indata))
