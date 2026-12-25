#!/usr/bin/env python3
# определяем что за железо и окружение
import os
import platform
import shutil
import subprocess


def detect_os():
    system = platform.system()
    if system == "Linux":
        # в /etc/os-release обычно лежит ID дистрибутива
        try:
            with open("/etc/os-release") as f:
                for line in f:
                    if line.startswith("ID="):
                        return "linux", line.split("=", 1)[1].strip().strip('"')
        except FileNotFoundError:
            pass
        return "linux", "unknown"
    elif system == "Windows":
        # если запущено через git bash, сюда попадем
        return "windows", "git-bash"
    return system.lower(), "unknown"


def check_cpu():
    # просто логические ядра, нам хватит
    return os.cpu_count() or 0


def check_ram():
    # на линуксе читаем meminfo, на винде пока вернем None
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemTotal:"):
                    kb = int(line.split()[1])
                    return kb // 1024
    except FileNotFoundError:
        pass
    return None


def check_docker():
    return shutil.which("docker") is not None


def check_nvidia_ctk():
    return shutil.which("nvidia-ctk") is not None


def check_gpu():
    # без nvidia-smi смысла смотреть дальше нет
    if shutil.which("nvidia-smi") is None:
        return None
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        line = out.strip().splitlines()[0]
        name, mem = [x.strip() for x in line.split(",")]
        return {"name": name, "vram_mb": int(mem.split()[0])}
    except Exception:
        return None


def get_hardware_info():
    os_name, distro = detect_os()
    return {
        "os": os_name,
        "distro": distro,
        "cpu_cores": check_cpu(),
        "ram_mb": check_ram(),
        "docker": check_docker(),
        "nvidia_ctk": check_nvidia_ctk(),
        "gpu": check_gpu(),
    }