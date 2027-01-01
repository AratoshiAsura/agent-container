#!/usr/bin/env python3
# генерация видео через ComfyUI API (LingBot 1.3B T2V)
import json
import os
import sys
import time
from pathlib import Path

import requests

COMFY_URL = "http://127.0.0.1:8188"
WORKSPACE = Path("/workspace")


def build_workflow(prompt, device="cpu", width=256, height=256, num_frames=5, steps=5, seed=42):
    # на cpu — минимальные параметры, на cuda — можно больше
    if device == "cuda":
        width, height, num_frames, steps = 832, 480, 81, 40
    return {
        "1": {
            "class_type": "LingBotLoader",
            "inputs": {
                "transformer_name": "LingBot_1.3b_DiT.safetensors",
                "vae_name": "LingBot_vae.safetensors",
                "device": device,
                "dtype": "bf16",
            },
        },
        "2": {
            "class_type": "LingBotTextEncode",
            "inputs": {
                "encoder_name": "LingBot_text-encoder.safetensors",
                "prompt": prompt,
                "negative_prompt": "",
                "keep_encoder_loaded": "no (free after encode)",
            },
        },
        "3": {
            "class_type": "LingBotSampler",
            "inputs": {
                "lingbot_model": ["1", 0],
                "embeds": ["2", 0],
                "width": width,
                "height": height,
                "num_frames": num_frames,
                "steps": steps,
                "guidance": 6.0,
                "shift": 3.0,
                "seed": seed,
                "offload_vae": "yes (low VRAM)",
                "vae_tiling": "off (stable colors, needs ~6GB free at decode)",
            },
        },
        "4": {
            "class_type": "CreateVideo",
            "inputs": {
                "fps": 24,
                "images": ["3", 0],
            },
        },
        "5": {
            "class_type": "SaveVideo",
            "inputs": {
                "filename_prefix": "LINGBOT/TEST_",
                "format": "mp4",
                "video": ["4", 0],
            },
        },
    }


def main():
    prompt_file = WORKSPACE / "video_prompt.txt"
    if not prompt_file.exists():
        print("нет video_prompt.txt")
        return 1
    prompt = prompt_file.read_text().strip()
    print(f"промпт: {prompt[:80]}...")

    # device из env или по умолчанию cpu
    device = os.environ.get("VIDEO_DEVICE", "cpu")
    print(f"device: {device}")

    wf = build_workflow(prompt, device=device)
    r = requests.post(f"{COMFY_URL}/prompt", json={"prompt": wf}, timeout=30)
    if r.status_code != 200:
        print(f"ошибка: {r.status_code} {r.text[:500]}")
        return 1
    prompt_id = r.json()["prompt_id"]
    print(f"prompt_id: {prompt_id}, ждём...")

    for _ in range(360):
        time.sleep(5)
        r = requests.get(f"{COMFY_URL}/history/{prompt_id}", timeout=10)
        if r.status_code == 200 and r.json():
            hist = r.json()[prompt_id]
            if hist.get("status", {}).get("completed"):
                for output in hist.get("outputs", {}).values():
                    for key in ("videos", "gifs", "images"):
                        for item in output.get(key, []):
                            fn = item.get("filename")
                            if fn:
                                vr = requests.get(f"{COMFY_URL}/view", params={"filename": fn}, timeout=60)
                                out = WORKSPACE / "video.mp4"
                                out.write_bytes(vr.content)
                                print(f"сохранено: {out}")
                                return 0
                print("файл не найден")
                return 1
        print("... ещё")
    print("таймаут")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
