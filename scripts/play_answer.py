#!/usr/bin/env python3
# следит за workspace/answer.wav и проигрывает его
import subprocess
import time
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent / "workspace"
ANSWER = WORKSPACE / "answer.wav"


def main():
    print("слежу за answer.wav...")
    last_mtime = 0
    while True:
        if ANSWER.exists():
            mtime = ANSWER.stat().st_mtime
            if mtime != last_mtime:
                last_mtime = mtime
                print(f"играю: {ANSWER}")
                subprocess.run(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", str(ANSWER)])
        time.sleep(0.5)


if __name__ == "__main__":
    main()