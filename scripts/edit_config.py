#!/usr/bin/env python3
# CLI-редактор configs/mods.yaml
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "configs" / "mods.yaml"


def load():
    with CONFIG.open() as f:
        return yaml.safe_load(f) or {}


def save(cfg):
    with CONFIG.open("w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)


def show(cfg):
    print("\nтекущий конфиг:")
    print(yaml.safe_dump(cfg, sort_keys=False))


def edit_mods(cfg):
    mods = cfg.get("mods", {})
    names = [n for n in mods if n != "llm"]
    print("\nмодификации (1-вкл, 0-выкл):")
    for i, n in enumerate(names, 1):
        print(f"  {i}) {n} = {mods[n]}")
    choice = input("номер для переключения (Enter — назад): ").strip()
    if not choice.isdigit():
        return cfg
    idx = int(choice) - 1
    if 0 <= idx < len(names):
        n = names[idx]
        mods[n] = not mods.get(n, False)
        print(f"{n} = {mods[n]}")

        if n == "video" and not mods[n]:
            cfg.pop("video", None)

        # конфликт 3d-модов: выключаем другой
        if n == "3d-triposg" and mods[n]:
            mods["3d-spellcast"] = False
        elif n == "3d-spellcast" and mods[n]:
            mods["3d-triposg"] = False

        # синхронизация 3d.tool
        if n == "3d-triposg":
            cfg.setdefault("3d", {})["tool"] = "triposg" if mods[n] else "none"
        elif n == "3d-spellcast":
            cfg.setdefault("3d", {})["tool"] = "spellcast3d" if mods[n] else "none"
    return cfg


def edit_video(cfg):
    if not cfg.get("mods", {}).get("video"):
        print("видео выключено")
        return cfg
    dev = cfg.get("video", {}).get("device", "cpu")
    print(f"\nvideo.device = {dev}")
    choice = input("новое значение (cuda/cpu, Enter — назад): ").strip().lower()
    if choice in ("cuda", "cpu"):
        cfg.setdefault("video", {})["device"] = choice
        print(f"video.device = {choice}")
    return cfg


def edit_features(cfg):
    feats = cfg.get("features", {})
    print("\nfeatures:")
    for k, v in feats.items():
        print(f"  {k} = {v}")
    choice = input("имя для переключения (Enter — назад): ").strip()
    if choice in feats:
        feats[choice] = not feats[choice]
        print(f"{choice} = {feats[choice]}")
    return cfg


def main():
    cfg = load()
    while True:
        show(cfg)
        print("1) модификации  2) video.device  3) features  0) сохранить и выйти")
        choice = input("> ").strip()
        if choice == "1":
            cfg = edit_mods(cfg)
        elif choice == "2":
            cfg = edit_video(cfg)
        elif choice == "3":
            cfg = edit_features(cfg)
        elif choice == "0":
            save(cfg)
            print("сохранено")
            return 0


if __name__ == "__main__":
    raise SystemExit(main())