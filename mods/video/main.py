#!/usr/bin/env python3
# генерация видео через ComfyUI API
import json
import time
from pathlib import Path

import requests

COMFY_URL = "http://localhost:8188"
WORKSPACE = Path("/workspace")


def main():
    prompt_file = WORKSPACE / "video_prompt.txt"
    if not prompt_file.exists():
        print("нет video_prompt.txt")
        return 1

    prompt = prompt_file.read_text().strip()
    print(f"промпт: {prompt[:80]}...")

    # TODO: отправить workflow в ComfyUI API
    # Пока заглушка — проверим, что ComfyUI отвечает
    try:
        r = requests.get(f"{COMFY_URL}/system_stats", timeout=5)
        print(f"ComfyUI: {r.status_code}")
    except requests.ConnectionError:
        print("ComfyUI не отвечает, проверь контейнер")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())