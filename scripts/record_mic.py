#!/usr/bin/env python3
# запись по Enter: нажал Enter — пишем, ещё Enter — стоп (до 60 сек)
import os
import queue
import sys
import time
from pathlib import Path

import numpy as np
import sounddevice as sd
import soundfile as sf

WORKSPACE = Path(__file__).resolve().parent.parent / "workspace"
MAX_SEC = 60
ENERGY_THRESHOLD = 0.01


def main():
    WORKSPACE.mkdir(exist_ok=True)
    info = sd.query_devices(kind="input")
    sr = int(info["default_samplerate"])
    print(f"микрофон: {info['name']}, sr={sr}")
    print("Enter — начать запись, Enter — стоп (макс 60 сек), 'q' — выход")

    while True:
        cmd = input("> ").strip().lower()
        if cmd == "q":
            print("выход")
            break

        print("пишу... (Enter — стоп)")
        frames = []
        stop = {"flag": False}

        def callback(indata, frames_count, time_info, status):
            if status:
                print(f"status: {status}", file=sys.stderr)
            frames.append(indata.copy())

        stream = sd.InputStream(
            device=3,   # фактический микрофон в программе
            samplerate=sr,
            channels=1,
            dtype="float32",
            callback=callback,
        )
        stream.start()

        t0 = time.time()
        # ждём Enter или таймаут 60 сек
        import select
        while True:
            if time.time() - t0 > MAX_SEC:
                print("лимит 60 сек")
                break
            if select.select([sys.stdin], [], [], 0.1)[0]:
                sys.stdin.readline()
                break
        stream.stop()
        stream.close()

        if not frames:
            print("пусто")
            continue

        audio = np.concatenate(frames, axis=0).flatten().astype(np.float32)
        energy = float(np.sqrt(np.mean(audio ** 2)))
        if energy < ENERGY_THRESHOLD:
            print(f"тихо (energy={energy:.4f}), пропускаю")
            continue

        out_tmp = WORKSPACE / "mic.tmp.wav"
        sf.write(out_tmp, audio, sr)
        os.replace(out_tmp, WORKSPACE / "mic.wav")
        print(f"записано: {WORKSPACE / 'mic.wav'} ({len(audio)/sr:.1f} сек, energy={energy:.4f})")


if __name__ == "__main__":
    main()