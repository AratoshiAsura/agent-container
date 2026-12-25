#!/usr/bin/env python3
# ставим ollama если нет и настраиваем хост
import json
import platform
import shutil
import subprocess
import time
import urllib.request


def is_installed():
    return shutil.which("ollama") is not None


def install_linux():
    print("ставлю ollama через curl | sh...")
    try:
        subprocess.run(
            "curl -fsSL https://ollama.com/install.sh | sh",
            shell=True,
            check=True,
        )
        return True
    except subprocess.CalledProcessError:
        print("не смог поставить ollama, попробуй вручную")
        return False


def configure_host_linux():
    dropin_dir = "/etc/systemd/system/ollama.service.d"
    dropin_file = f"{dropin_dir}/override.conf"
    content = '[Service]\nEnvironment="OLLAMA_HOST=0.0.0.0:11434"\n'

    try:
        subprocess.run(["sudo", "mkdir", "-p", dropin_dir], check=True)
        subprocess.run(
            ["sudo", "tee", dropin_file],
            input=content,
            text=True,
            stdout=subprocess.DEVNULL,
            check=True,
        )
        subprocess.run(["sudo", "systemctl", "daemon-reload"], check=True)
        subprocess.run(["sudo", "systemctl", "restart", "ollama"], check=True)
        # даем олламе пару секунд подняться после рестарта
        time.sleep(2)
        return True
    except subprocess.CalledProcessError:
        print("не получилось настроить systemd, сделай руками:")
        print(f"  sudo mkdir -p {dropin_dir}")
        print(f"  echo '{content.strip()}' | sudo tee {dropin_file}")
        print("  sudo systemctl daemon-reload && sudo systemctl restart ollama")
        return False


def is_configured():
    # смотрим, слушает ли оллама на всех интерфейсах
    try:
        out = subprocess.check_output(["ss", "-tlnp"], text=True)
        for line in out.splitlines():
            if "11434" in line and ("0.0.0.0" in line or "*:" in line):
                return True
    except Exception:
        pass
    return False


def list_models():
    # через api проще чем парсить ollama list
    try:
        with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=5) as r:
            data = json.loads(r.read())
        return [m["name"] for m in data.get("models", [])]
    except Exception as e:
        print(f"не смог получить список моделей: {e}")
        return []


def pull_model(name):
    print(f"качаю {name}, подожди...")
    try:
        subprocess.run(["ollama", "pull", name], check=True)
        return True
    except subprocess.CalledProcessError:
        print("не смог скачать")
        return False


def pick_model(models):
    # если есть модели — показываем список, вводишь цифру
    if not models:
        print("загруженных моделей нет")
        name = input("введи имя модели (например qwen2.5:3b): ").strip()
        return name or None

    print("доступные модели:")
    for i, m in enumerate(models, 1):
        print(f"  {i}) {m}")

    choice = input("выбери номер или введи имя (Enter — пропустить): ").strip()
    if not choice:
        return None
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(models):
            return models[idx]
        print("неверный номер")
        return None
    # если ввели имя — вернём как есть, ollama pull сам разберётся
    return choice


def main():
    os_name = platform.system()

    if os_name == "Windows":
        print("на винде поставь ollama вручную с ollama.com/download")
        print("и убедись что OLLAMA_HOST=0.0.0.0:11434 в переменных среды")
        return 0

    if os_name != "Linux":
        print(f"неизвестная ос: {os_name}, пропускаем")
        return 0

    if not is_installed():
        if not install_linux():
            return 1

    if not is_configured():
        if not configure_host_linux():
            return 1
    else:
        print("ollama уже настроен на 0.0.0.0:11434")

    print("ollama готов, слушает 0.0.0.0:11434")

    models = list_models()
    picked = pick_model(models)

    if picked is None:
        print("ничего не качаем")
        return 0

    if picked in models:
        print(f"{picked} уже есть")
        return 0

    if not pull_model(picked):
        return 1

    print(f"{picked} готова")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())