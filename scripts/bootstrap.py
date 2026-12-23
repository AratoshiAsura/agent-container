#!/usr/bin/env python3
# точка входа, пока только проверяем окружение
import sys
from detect_hardware import get_hardware_info


def main():
    info = get_hardware_info()

    print(f"OS: {info['os']} ({info['distro']})")

    if not info["docker"]:
        print("docker не найден, поставь docker и повтори")
        # на arch: sudo pacman -S docker
        # на debian: sudo apt install docker.io
        return 1
    print("docker: ok")

    print(f"CPU cores: {info['cpu_cores']}")
    if info["ram_mb"]:
        print(f"RAM: {info['ram_mb']} MB")
    else:
        print("RAM: не определилось")
    
    if not info["nvidia_ctk"]:
        print("nvidia-container-toolkit не найден, gpu в контейнерах не будет")
    else:
        print("nvidia-container-toolkit: ok")

    if info["gpu"] is None:
        print("gpu не найден или драйвер не установлен")
    else:
        print(f"GPU: {info['gpu']['name']}, VRAM: {info['gpu']['vram_mb']} MB")

    return 0


if __name__ == "__main__":
    sys.exit(main())