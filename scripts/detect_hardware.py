#!/usr/bin/env python3
# определяем что за железо и окружение
import platform
import shutil
import subprocess
import os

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


def check_docker():
    return shutil.which("docker") is not None


def check_cpu():
    # os.cpu_count() возвращает число логических ядер
    return os.cpu_count() or 0

def check_ram():
    # на linux читаем /proc/meminfo, на windows это не сработает
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemTotal:"):
                    # в meminfo память в килобайтах
                    kb = int(line.split()[1])
                    return kb // 1024
    except FileNotFoundError:
        pass
    return None

def check_nvidia_ctk():
    return shutil.which("nvidia-ctk") is not None


def check_gpu():
    # nvidia-smi нет
    if shutil.which("nvidia-smi") is None:
        return None
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
            text=True,
            stderr=subprocess.DEVNULL,
        )
        # берем первую карту, нам больше и не надо
        line = out.strip().splitlines()[0]
        name, mem = [x.strip() for x in line.split(",")]
        return {"name": name, "vram_mb": int(mem.split()[0])}
    except Exception:
        # если nvidia-smi есть, но что-то пошло не так, просто вернем None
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