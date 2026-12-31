# Agent Container — локальный ИИ-агент (код + голос + видео + 3D)

Локальный ИИ-агент, который умеет:
- **кодить** — через `lcode` в изолированном контейнере (`agent`);
- **говорить и слушать** — STT (`faster-whisper`) + TTS (`Qwen3-TTS-streaming`), два персонажа (Робот / Аска);
- **генерировать видео** — ComfyUI + `LingBot 1.3B` (T2V), с авто-выбором `device` (cuda/cpu);
- **помогать с 3D** — `TripoSG` (изображение → 3D-меш) или `Spellcast3D` (полный конвейер).

Всё работает локально, без облачных API (кроме опционального `OLLAMA_API_KEY` для web-search). Управление — через `bootstrap.sh`, `edit_config.py` и `docker compose`.

> **Статус**: MVP-ядро готово. Генерация видео и 3D требуют GPU (NVIDIA CUDA) и проверяются на десктопе с RTX 3070. На ноутбуке с AMD Vega работают код-агент, голос и CPU-заглушки.

---

## Возможности

| Модуль | Что делает | Где работает |
|---|---|---|
| **agent** | `lcode` (код-агент) + Ollama | Linux / Windows (Docker) |
| **voice** | STT → LLM → TTS, два персонажа | Linux (PipeWire/Pulse) |
| **video** | ComfyUI + LingBot 1.3B (T2V) | NVIDIA CUDA (AMD — CPU, медленно) |
| **3d-triposg** | TripoSG: изображение → `.glb` | NVIDIA CUDA (≥8GB VRAM) |
| **3d-spellcast** | Spellcast3D: полный 3D-конвейер | опционально (AGPL-3.0) |
| **avatar-vtube** | VTube Studio / Live2D | P2 (заглушка) |
| **web-search** | поиск через Ollama API | флаг в `configs/mods.yaml` |

---

## Требования

- **Docker** (Linux: `docker` + `nvidia-container-toolkit` для GPU; Windows: Docker Desktop + WSL2)
- **Ollama** (локальный LLM, `OLLAMA_HOST=0.0.0.0:11434`)
- **Python 3.12+** (для `bootstrap.py`, `edit_config.py`, `detect_hardware.py`)
- **PyYAML** (`pip install pyyaml` или `pacman -S python-pyyaml`)
- **GPU** (опционально): NVIDIA RTX 3070 8GB+ для видео/3D; AMD Vega — только код/голос/CPU-заглушки
---

## Архитектура

agent-container/
├── bootstrap.sh              # обёртка → scripts/bootstrap.py
├── demo.sh                   # демо-режим с лимитами
├── docker-compose.yml        # сервисы: agent, voice, video-nvidia/amd, 3d-*
├── scripts/
│   ├── bootstrap.py          # интерактивный/CLI-выбор модификаций
│   ├── detect_hardware.py    # OS/CPU/RAM/GPU (NVIDIA/AMD/CPU)
│   ├── install_ollama.py     # установка Ollama + список моделей
│   ├── launch_stack.py       # запуск с проверкой ресурсов + video.device
│   ├── edit_config.py        # CLI-редактор configs/mods.yaml
│   ├── mods.py               # менеджер модификаций
│   ├── record_mic.py         # запись с микрофона (хост)
│   ├── play_answer.py        # воспроизведение answer.wav (хост)
│   └── switch_persona.py     # переключение персонажей
├── dockerfiles/
│   ├── Dockerfile.agent      # lcode + Python
│   ├── Dockerfile.voice      # faster-whisper + Qwen3-TTS-streaming
│   ├── Dockerfile.video      # ComfyUI + LingBot (cu130 / rocm7.2)
│   └── Dockerfile.3d         # TripoSG / Spellcast3D
├── mods/
│   ├── voice/                # mod.yaml, main.py, stt.py, tts.py, dialog.py, personas.yaml, voices/
│   ├── video/                # mod.yaml, models/ (LingBot safetensors)
│   ├── 3d-triposg/           # mod.yaml
│   ├── 3d-spellcast/         # mod.yaml
│   └── avatar-vtube/         # mod.yaml
├── video/                    # main.py (ComfyUI API)
├── 3d/                       # main.py, TripoSG/
├── configs/
│   ├── mods.yaml             # выбор модификаций, video.device, features
│   └── models.json           # провайдер Ollama
├── policies/
│   ├── openshell.yaml        # egress-политика (Ollama, web-search)
│   └── resource.yaml         # (reslock)
└── workspace/                # рабочая директория агента (не в git)

---

## Быстрый старт

```bash
git clone <repo-url> && cd agent-container
./bootstrap.sh