#!/usr/bin/env python3
# запускаем стек с учётом включённых модификаций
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


def get_profiles(cfg):
    # модификации, которые включены
    mods = cfg.get("mods", {})
    profiles = []
    for name, enabled in mods.items():
        if name == "llm":
            continue  # llm на хосте, не профиль
        if enabled:
            profiles.append(name)
    return profiles


def run_compose(*args):
    if shutil.which("docker") is None:
        print("docker не найден")
        return 1
    try:
        subprocess.run(
            ["docker", "compose", *args],
            cwd=ROOT,
            check=True,
        )
        return 0
    except subprocess.CalledProcessError:
        print("docker compose упал")
        return 1


def main():
    info = get_hardware_info()

    if info["gpu"] is None:
        print("gpu не найден, продолжаем без проверки vram")
    else:
        vram = info["gpu"]["vram_mb"]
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

    answer = input("запускаем стек? (y/n): ").strip().lower()
    if answer != "y":
        print("отменено")
        return 0

    # собираем команду с профилями
    compose_args = []
    for p in profiles:
        compose_args.extend(["--profile", p])
    compose_args.extend(["up", "-d"])

    return run_compose(*compose_args)


if __name__ == "__main__":
    sys.exit(main())