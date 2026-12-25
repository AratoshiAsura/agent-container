#!/usr/bin/env python3
# менеджер модификаций: список, включить, выключить
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MODS_DIR = ROOT / "mods"
CONFIG = ROOT / "configs" / "mods.yaml"


def load_config():
    if not CONFIG.exists():
        return {"mods": {}, "features": {}, "3d": {"tool": "none"}}
    with CONFIG.open() as f:
        return yaml.safe_load(f) or {}


def save_config(cfg):
    # сохраняем как есть, без лишних комментариев
    with CONFIG.open("w") as f:
        yaml.safe_dump(cfg, f, sort_keys=False)


def list_mods():
    cfg = load_config()
    mods_cfg = cfg.get("mods", {})

    for mod_dir in sorted(MODS_DIR.iterdir()):
        if not mod_dir.is_dir():
            continue
        meta_file = mod_dir / "mod.yaml"
        if not meta_file.exists():
            continue
        with meta_file.open() as f:
            meta = yaml.safe_load(f) or {}
        name = meta.get("name", mod_dir.name)
        enabled = mods_cfg.get(name, False)
        status = "вкл" if enabled else "выкл"
        print(f"{name:15} [{status}]  {meta.get('description', '')}")


def get_meta(name):
    for mod_dir in MODS_DIR.iterdir():
        if not mod_dir.is_dir():
            continue
        meta_file = mod_dir / "mod.yaml"
        if not meta_file.exists():
            continue
        with meta_file.open() as f:
            meta = yaml.safe_load(f) or {}
        if meta.get("name") == name:
            return meta, mod_dir
    return None, None


def enable(name):
    cfg = load_config()
    mods_cfg = cfg.setdefault("mods", {})

    meta, _ = get_meta(name)
    if meta is None:
        print(f"модификация {name} не найдена")
        return 1

    # проверяем конфликты
    for conflict in meta.get("conflicts", []) or []:
        if mods_cfg.get(conflict):
            print(f"конфликт: {name} несовместима с {conflict}, сначала выключи {conflict}")
            return 1

    # проверяем requires
    for req in meta.get("requires", []) or []:
        if not mods_cfg.get(req):
            print(f"требуется {req}, сначала включи его")
            return 1

    mods_cfg[name] = True

    # синхронизируем 3d.tool
    if name == "3d-triposg":
        cfg.setdefault("3d", {})["tool"] = "triposg"
    elif name == "3d-spellcast":
        cfg.setdefault("3d", {})["tool"] = "spellcast3d"

    save_config(cfg)
    print(f"{name} включена")
    return 0


def disable(name):
    cfg = load_config()
    mods_cfg = cfg.setdefault("mods", {})

    if name not in mods_cfg:
        print(f"модификация {name} не найдена в конфиге")
        return 1

    mods_cfg[name] = False

    if name == "3d-triposg" or name == "3d-spellcast":
        cfg.setdefault("3d", {})["tool"] = "none"

    save_config(cfg)
    print(f"{name} выключена")
    return 0


def install(name):
    meta, mod_dir = get_meta(name)
    if meta is None:
        print(f"модификация {name} не найдена")
        return 1
    install_script = mod_dir / "install.py"
    if not install_script.exists():
        print(f"у {name} нет install.py")
        return 1
    print(f"установка {name} пока не реализована")
    return 0


def main():
    if len(sys.argv) < 2:
        print("использование: mods.py <list|enable|disable|install> [имя]")
        return 1

    cmd = sys.argv[1]
    if cmd == "list":
        list_mods()
        return 0

    if len(sys.argv) < 3:
        print(f"нужно имя модификации для {cmd}")
        return 1

    name = sys.argv[2]

    if cmd == "enable":
        return enable(name)
    if cmd == "disable":
        return disable(name)
    if cmd == "install":
        return install(name)

    print(f"неизвестная команда: {cmd}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())