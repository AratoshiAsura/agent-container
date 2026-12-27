#!/usr/bin/env python3
# цикл: ждём wav -> STT -> LLM -> TTS, переключатель через voice_cmd.txt
import subprocess
import sys
import time
from pathlib import Path

import yaml

from stt import STT
from tts import TTS
from dialog import ask_llm

ROOT = Path("/voice")
PERSONAS = ROOT / "personas.yaml"
WORKSPACE = Path("/workspace")


def load_personas():
    with PERSONAS.open() as f:
        return yaml.safe_load(f)["personas"]


def main():
    personas = load_personas()
    current = "companion"

    stt = STT()
    tts = TTS()

    print(f"голос готов. персонаж: {personas[current]['name']}")
    print("команды: /robot, /companion, /exit (через voice_cmd.txt)")

    while True:
        cmd_file = WORKSPACE / "voice_cmd.txt"
        if cmd_file.exists():
            cmd = cmd_file.read_text().strip()
            cmd_file.unlink()
            if cmd in ("/robot", "/companion"):
                current = cmd[1:]
                print(f"персонаж: {personas[current]['name']}")
            elif cmd == "/exit":
                print("выход")
                break

        in_file = WORKSPACE / "mic.wav"
        if not in_file.exists():
            time.sleep(0.5)
            continue

        size1 = in_file.stat().st_size
        time.sleep(0.3)
        size2 = in_file.stat().st_size
        if size1 != size2:
            continue

        print(f"слушаю: {in_file}")
        text = stt.transcribe(str(in_file))
        in_file.unlink()

        if not text.strip():
            continue

        print(f"распознано: {text}")
        print(f"думаю ({personas[current]['name']})...")
        answer = ask_llm(text, personas[current]["system_prompt"])
        print(f"ответ: {answer}")

        print("синтезирую...")
        out_path = WORKSPACE / "answer.wav"
        tts.synth_to_file(
            text=answer,
            ref_audio=str(ROOT / personas[current]["voice_ref"]),
            ref_text=personas[current]["voice_text"],
            out_path=str(out_path),
        )
        print(f"готово: {out_path}")

        # проигрываем ответ
        subprocess.run(
            ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", str(out_path)]
        )


if __name__ == "__main__":
    sys.exit(main())