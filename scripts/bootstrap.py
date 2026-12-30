#!/usr/bin/env python3
# точка входа: проверка окружения + выбор модификаций
import argparse
import subprocess
import sys
from pathlib import Path

import yaml

from detect_hardware import get_hardware_info


ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "configs" / "mods.yaml"
MODS_DIR = ROOT / "mods"


def load_config():
    if not CONFIG.exists():
        return {"mods": {"llm": True}, "features": {"web_search": True}, "3d": {"tool": "none"}}
    with CONFIG.open() as f:
        return yaml.safe_load(f) or {}


def save_config(cfg):
    with CONFIG.open("w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)


def list_mod_names():
    names = []
    for d in sorted(MODS_DIR.iterdir()):
        if d.is_dir() and (d / "mod.yaml").exists():
            names.append(d.name)
    return names


def ask_yes_no(prompt, default=False):
    suffix = "[Y/n]" if default else "[y/N]"
    answer = input(f"{prompt} {suffix}: ").strip().lower()
    if not answer:
        return default
    if answer in ("n", "no", "н", "нет"):
        return False
    return answer in ("y", "yes", "д", "да")

def recommend_video_device(hw):
    # рекомендация device для видео по железу
    gpu = hw.get("gpu")
    if gpu and gpu.get("vendor") == "nvidia":
        return "cuda"
    return "cpu"

def interactive_setup(cfg):
    print("\n--- настройка модификаций ---")

    # web-search
    web_default = cfg.get("features", {}).get("web_search", True)
    web = ask_yes_no("включить web-search?", default=web_default)
    cfg.setdefault("features", {})["web_search"] = web

    # 3d инструмент
    print("\nвыбери 3D-инструмент:")
    print("  1) TripoSG (рекомендуется, MIT, ~15GB диска)")
    print("  2) Spellcast3D (AGPL, ~103GB диска, полный конвейер)")
    print("  3) не устанавливать")
    choice = input("номер [1]: ").strip() or "1"
    tool_map = {"1": "triposg", "2": "spellcast3d", "3": "none"}
    tool = tool_map.get(choice, "triposg")

    # сброс 3d-модов перед установкой выбора
    cfg.setdefault("mods", {})["3d-triposg"] = False
    cfg["mods"]["3d-spellcast"] = False
    if tool == "triposg":
        cfg["mods"]["3d-triposg"] = True
    elif tool == "spellcast3d":
        cfg["mods"]["3d-spellcast"] = True
    cfg.setdefault("3d", {})["tool"] = tool

    # остальные модификации
    # остальные модификации
    for name in list_mod_names():
        if name.startswith("3d-"):
            continue  # уже обработали
        current = cfg.get("mods", {}).get(name, False)
        cfg.setdefault("mods", {})[name] = ask_yes_no(f"включить {name}?", default=current)

    # если video включён — спросить device (cuda/cpu)
    if cfg.get("mods", {}).get("video"):
        rec = recommend_video_device(get_hardware_info())
        print(f"\nвидео: рекомендую device={rec}")
        choice = input("device (cuda/cpu) [Enter — рекомендация]: ").strip().lower() or rec
        if choice not in ("cuda", "cpu"):
            choice = rec
        cfg.setdefault("video", {})["device"] = choice
        if choice == "cpu":
            print("внимание: видео на cpu — очень медленно, возможен таймаут")

    if not cfg.get("mods", {}).get("video"):
        cfg.pop("video", None)

    return cfg


def non_interactive_setup(cfg, args):
    print("неинтерактивный режим")

    if args.web_search is not None:
        cfg.setdefault("features", {})["web_search"] = args.web_search

    if args.tool_3d:
        # сброс
        cfg.setdefault("mods", {})["3d-triposg"] = False
        cfg["mods"]["3d-spellcast"] = False
        if args.tool_3d == "triposg":
            cfg["mods"]["3d-triposg"] = True
        elif args.tool_3d == "spellcast3d":
            cfg["mods"]["3d-spellcast"] = True
        cfg.setdefault("3d", {})["tool"] = args.tool_3d

    if args.mods is not None:
        selected = set(args.mods.split(",")) if args.mods else set()
        for name in list_mod_names():
            if name.startswith("3d-"):
                continue
            cfg.setdefault("mods", {})[name] = name in selected
    if args.video_device:
        cfg.setdefault("video", {})["device"] = args.video_device
    elif cfg.get("mods", {}).get("video"):
        cfg.setdefault("video", {})["device"] = recommend_video_device(get_hardware_info())    

    if not cfg.get("mods", {}).get("video"):
        cfg.pop("video", None)

    return cfg


def main():
    parser = argparse.ArgumentParser(description="bootstrap агента")
    parser.add_argument("--yes", action="store_true", help="неинтерактивный режим")
    parser.add_argument("--web-search", dest="web_search", action="store_true", default=None)
    parser.add_argument("--no-web-search", dest="web_search", action="store_false")
    parser.add_argument("--mods", type=str, default=None, help="список через запятую: voice,video")
    parser.add_argument("--3d", dest="tool_3d", choices=["triposg", "spellcast3d", "none"], default=None)
    parser.add_argument("--up", action="store_true", help="запустить стек после настройки")
    parser.add_argument("--video-device", dest="video_device", choices=["cuda", "cpu"], default=None)
    args = parser.parse_args()

    info = get_hardware_info()
    print(f"OS: {info['os']} ({info['distro']})")
    print(f"CPU: {info['cpu']}")
    print(f"CPU cores: {info['cpu_cores']}")
    if info["ram_mb"]:
        print(f"RAM: {info['ram_mb']} MB")
    else:
        print("RAM: n/a")

    if not info["docker"]:
        print("docker не найден, поставь docker и повтори")
        return 1
    print("docker: ok")

    if info["nvidia_ctk"]:
        print("nvidia-container-toolkit: ok")
    elif info["gpu"] and info["gpu"]["vendor"] == "nvidia":
        print("nvidia-container-toolkit не найден, gpu в контейнерах не будет")
    else:
        print("nvidia-container-toolkit: n/a (нет nvidia)")

    gpu = info["gpu"]
    if gpu is None:
        print("GPU: не найден (только CPU)")
    elif gpu["vram_mb"] is None:
        print(f"GPU: {gpu['name']} ({gpu['vendor']}), VRAM: n/a")
    else:
        print(f"GPU: {gpu['name']} ({gpu['vendor']}), VRAM: {gpu['vram_mb']} MB")

    cfg = load_config()

    if args.yes:
        cfg = non_interactive_setup(cfg, args)
    else:
        cfg = interactive_setup(cfg)


    save_config(cfg)
    print("\nконфиг сохранён:")
    print(yaml.safe_dump(cfg, sort_keys=False))

    if args.up:
        print("\nзапускаем стек...")
        profiles = [
            name for name, enabled in cfg.get("mods", {}).items()
            if enabled and name != "llm"
        ]
        compose_args = []
        for p in profiles:
            compose_args.extend(["--profile", p])
        compose_args.extend(["up", "-d"])
        try:
            subprocess.run(["docker", "compose", *compose_args], cwd=ROOT, check=True)
        except subprocess.CalledProcessError:
            print("docker compose упал")
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())