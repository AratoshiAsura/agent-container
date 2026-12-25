#!/usr/bin/env python3
# слух: faster-whisper
from faster_whisper import WhisperModel


class STT:
    def __init__(self, model_size="base", device="cpu", compute_type="int8"):
        # base — компромисс скорость/качество, на ноуте ок
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe(self, audio_path):
        segments, _ = self.model.transcribe(audio_path, language="ru")
        return " ".join(seg.text.strip() for seg in segments).strip()