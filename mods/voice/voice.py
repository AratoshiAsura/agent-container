#!/usr/bin/env python3
# запуск голосового диалога через NeuroVT
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOICE_DIR = ROOT / "voice"

def main():
    if not VOICE_DIR.exists():
        print("voice не установлен, запусти bootstrap с --mods voice")
        return 1
    subprocess.run([sys.executable, "main.py"], cwd=VOICE_DIR)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())