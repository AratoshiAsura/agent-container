#!/usr/bin/env python3
# точка входа 3D-модуля
import os
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path("/3d")
WORKSPACE = Path("/workspace")
CONFIG = Path("/workspace/configs/mods.yaml")


def load_config():
    if not CONFIG.exists():
        return {"3d": {"tool": "none"}}
    with CONFIG.open() as f:
        return yaml.safe_load(f) or {}


def run_triposg():
    # TripoSG требует CUDA
    device = os.environ.get("DEVICE", "cpu")
    if device != "cuda":
        print("triposg: требуется CUDA GPU, на CPU не запускаем")
        return 0
    image = WORKSPACE / "3d_input.png"
    if not image.exists():
        print("triposg: нет /workspace/3d_input.png")
        return 1
    cmd = [
        "python", "-m", "scripts.inference_triposg",
        "--image-input", str(image),
        "--output-path", str(WORKSPACE / "output.glb"),
    ]
    print("triposg: запуск...")
    subprocess.run(cmd, cwd="/3d/triposg", check=True)
    print("triposg: готово")
    return 0


def run_spellcast():
    print("spellcast3d: заглушка")
    return 0


def main():
    cfg = load_config()
    tool = cfg.get("3d", {}).get("tool", "none")
    print(f"3d tool: {tool}")
    if tool == "triposg":
        return run_triposg()
    if tool == "spellcast3d":
        return run_spellcast()
    print("3d не выбран")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())