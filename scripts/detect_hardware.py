#!/usr/bin/env python3
# определяем что за железо и окружение (linux + windows)
import os
import platform
import shutil
import subprocess
from pathlib import Path

try:
    import psutil
except ImportError:
    psutil = None


def detect_os():
    system = platform.system()
    if system == "Linux":
        try:
            with open("/etc/os-release") as f:
                for line in f:
                    if line.startswith("ID="):
                        return "linux", line.split("=", 1)[1].strip().strip('"')
        except FileNotFoundError:
            pass
        return "linux", "unknown"
    elif system == "Windows":
        return "windows", "windows"
    return system.lower(), "unknown"


def check_cpu():
    # на linux модель cpu в /proc/cpuinfo
    try:
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except FileNotFoundError:
        pass
    return platform.processor() or "unknown"


def check_cpu_cores():
    return os.cpu_count() or 0


def check_ram():
    if psutil is not None:
        try:
            return int(psutil.virtual_memory().total // (1024 * 1024))
        except Exception:
            pass
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemTotal:"):
                    kb = int(line.split()[1])
                    return kb // 1024
    except FileNotFoundError:
        pass
    return None


def check_nvidia():
    if shutil.which("nvidia-smi") is None:
        return None
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=5,
        )
        line = out.strip().splitlines()[0]
        name, mem = [x.strip() for x in line.split(",")]
        return {"vendor": "nvidia", "name": name, "vram_mb": int(mem.split()[0])}
    except Exception:
        return None


def check_amd_linux():
    if not Path("/dev/kfd").exists():
        return None
    if shutil.which("lspci") is None:
        return {"vendor": "amd", "name": "AMD GPU", "vram_mb": None}
    try:
        out = subprocess.check_output(["lspci"], text=True, timeout=5)
        for line in out.splitlines():
            if "VGA" in line or "3D controller" in line:
                if "AMD" in line or "ATI" in line:
                    name = line.split(":")[-1].strip()
                    return {"vendor": "amd", "name": name, "vram_mb": None}
    except Exception:
        pass
    return {"vendor": "amd", "name": "AMD GPU", "vram_mb": None}


def check_amd_windows():
    if shutil.which("powershell") is None:
        return None
    try:
        out = subprocess.check_output(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-CimInstance Win32_VideoController | Select-Object -ExpandProperty Name",
            ],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=8,
        )
        for line in out.splitlines():
            line = line.strip()
            if not line:
                continue
            if "AMD" in line or "Radeon" in line:
                return {"vendor": "amd", "name": line, "vram_mb": None}
            if "NVIDIA" in line or "GeForce" in line:
                return {"vendor": "nvidia", "name": line, "vram_mb": None}
    except Exception:
        pass
    return None


def check_gpu():
    gpu = check_nvidia()
    if gpu is not None:
        return gpu
    os_name, _ = detect_os()
    if os_name == "linux":
        return check_amd_linux()
    if os_name == "windows":
        return check_amd_windows()
    return None


def check_docker():
    return shutil.which("docker") is not None


def check_nvidia_ctk():
    return shutil.which("nvidia-ctk") is not None


def get_hardware_info():
    os_name, distro = detect_os()
    return {
        "os": os_name,
        "distro": distro,
        "cpu": check_cpu(),
        "cpu_cores": check_cpu_cores(),
        "ram_mb": check_ram(),
        "docker": check_docker(),
        "nvidia_ctk": check_nvidia_ctk(),
        "gpu": check_gpu(),
    }