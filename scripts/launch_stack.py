#!/usr/bin/env python3
# запуск стека с учётом включённых модификаций и video.device
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

from detect_hardware import get_hardware_info

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "configs" / "mods.yaml"

AGENT_RAM_MB = 4096
MIN_FREE_VRAM_MB = 1024


def load_config():
    if not CONFIG.exists():
        return {"mods": {}, "features": {}, "3d": {"tool": "none"}}
    with CONFIG.open() as f:
        return yaml.safe_load(f) or {}


def recommend_video_device(hw):
    gpu = hw.get("gpu")
    if gpu and gpu.get("vendor") == "nvidia":
        return "cuda"
    return "cpu"


def get_profiles(cfg):
    mods = cfg.get("mods", {})
    profiles = []
    for name, enabled in mods.items():
        if name == "llm":
            continue
        if not enabled:
            continue
        if name == "video":
            device = cfg.get("video", {}).get("device", "cpu")
            profile = "video-nvidia" if device == "cuda" else "video-amd"
            profiles.append(profile)
        else:
            profiles.append(name)
    return profiles


def run_compose(*args, env=None):
    if shutil.which("docker") is None:
        print("docker не найден")
        return 1
    try:
        subprocess.run(
            ["docker", "compose", *args],
            cwd=ROOT,
            check=True,
            env=env,
        )
        return 0
    except subprocess.CalledProcessError:
        print("docker compose упал")
        return 1


def main():
    parser = argparse.ArgumentParser(description="запуск стека")
    parser.add_argument("--video-device", dest="video_device", choices=["cuda", "cpu"], default=None)
    parser.add_argument("--yes", action="store_true", help="не спрашивать подтверждение")
    args = parser.parse_args()

    info = get_hardware_info()

    if info["gpu"] is None:
        print("gpu не найден, продолжаем без проверки vram")
    else:
        gpu = info["gpu"]
        vram = gpu.get("vram_mb")
        if vram is None:
            print(f"gpu: {gpu['name']} ({gpu['vendor']}), vram n/a")
        else:
            print(f"vram: {vram} MB")
            if vram < MIN_FREE_VRAM_MB:
                print(f"мало vram, меньше {MIN_FREE_VRAM_MB} MB")

    ram = info["ram_mb"]
    if ram is not None and ram < AGENT_RAM_MB:
        print(f"ram мало: {ram} MB, агенту нужно {AGENT_RAM_MB} MB")
        return 1

    cfg = load_config()
    profiles = get_profiles(cfg)
    if profiles:
        print(f"включённые модификации: {', '.join(profiles)}")
    else:
        print("модификации не включены, запускаем только agent")

    # video.device
    video_enabled = cfg.get("mods", {}).get("video", False)
    video_device = args.video_device or cfg.get("video", {}).get("device") or recommend_video_device(info)

    if video_enabled:
        print(f"видео: device={video_device}")
        if video_device == "cpu":
            print("внимание: видео на cpu — очень медленно, возможен таймаут")
    else:
        video_device = None

    if not args.yes:
        answer = input("запускаем стек? (y/n): ").strip().lower()
        if answer != "y":
            print("отменено")
            return 0

    env = os.environ.copy()
    if video_device:
        env["VIDEO_DEVICE"] = video_device

    compose_args = []
    for p in profiles:
        compose_args.extend(["--profile", p])
    compose_args.extend(["up", "-d"])

    return run_compose(*compose_args, env=env)


if __name__ == "__main__":
    sys.exit(main())