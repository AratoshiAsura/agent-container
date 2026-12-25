#!/usr/bin/env python3
# точка входа: тест STT -> LLM -> TTS на wav-файле
import sys
from pathlib import Path

import yaml

from stt import STT
from tts import TTS
from dialog import ask_llm

ROOT = Path("/voice")
PERSONAS = ROOT / "personas.yaml"

def load_personas():
    with PERSONAS.open() as f:
        return yaml.safe_load(f)["personas"]

def main():
    if len(sys.argv) < 2:
        print("использование: main.py <audio.wav> [persona]")
        return 1

    audio_path = sys.argv[1]
    persona_name = sys.argv[2] if len(sys.argv) > 2 else "companion"

    personas = load_personas()
    persona = personas[persona_name]

    stt = STT()
    tts = TTS()

    print(f"слушаю: {audio_path}")
    text = stt.transcribe(audio_path)
    print(f"распознано: {text}")

    print(f"думаю ({persona['name']})...")
    answer = ask_llm(text, persona["system_prompt"])
    print(f"ответ: {answer}")

    print("синтезирую...")
    out_path = "/workspace/answer.wav"
    tts.synth_to_file(
        text=answer,
        ref_audio=persona["voice_ref"],
        ref_text=persona["voice_text"],
        out_path=out_path,
    )
    print(f"готово: {out_path}")
    return 0

if __name__ == "__main__":
    sys.exit(main())