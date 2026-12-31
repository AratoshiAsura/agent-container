# Agent Container — локальный ИИ-агент (код + голос + видео + 3D)

Локальный ИИ-агент, который умеет:
- кодить — через `lcode` в изолированном контейнере (`agent`);
- говорить и слушать — STT (`faster-whisper`) + TTS (`Qwen3-TTS-streaming`), два персонажа (Робот / Аска);
- генерировать видео — ComfyUI + `LingBot 1.3B` (T2V), с авто-выбором `device` (`cuda`/`cpu`);
- помогать с 3D — `TripoSG` (изображение → 3D-меш) или `Spellcast3D` (полный конвейер).

Всё работает локально, без облачных API (кроме опционального `OLLAMA_API_KEY` для web-search). Управление — через `bootstrap.sh`, `edit_config.py` и `docker compose`.

Статус: MVP-ядро готово. Генерация видео и 3D требуют GPU (NVIDIA CUDA) и проверяются на десктопе с RTX 3070. На ноутбуке с AMD Vega работают код-агент, голос и CPU-заглушки.

---

## Возможности

Модуль agent — `lcode` (код-агент) + Ollama — Linux / Windows (Docker).
Модуль voice — STT → LLM → TTS, два персонажа — Linux (PipeWire/Pulse).
Модуль video — ComfyUI + LingBot 1.3B (T2V) — NVIDIA CUDA (AMD — CPU, медленно).
Модуль 3d-triposg — TripoSG: изображение → `.glb` — NVIDIA CUDA (≥8GB VRAM).
Модуль 3d-spellcast — Spellcast3D: полный 3D-конвейер — опционально (AGPL-3.0).
Модуль avatar-vtube — VTube Studio / Live2D — P2 (заглушка).
Модуль web-search — поиск через Ollama API — флаг в `configs/mods.yaml`.

---

## Требования

- Docker (Linux: `docker` + `nvidia-container-toolkit` для GPU; Windows: Docker Desktop + WSL2)
- Ollama (локальный LLM, `OLLAMA_HOST=0.0.0.0:11434`)
- Python 3.12+ (для `bootstrap.py`, `edit_config.py`, `detect_hardware.py`)
- PyYAML (`pip install pyyaml` или `pacman -S python-pyyaml`)
- GPU (опционально): NVIDIA RTX 3070 8GB+ для видео/3D; AMD Vega — только код/голос/CPU-заглушки

---

## Быстрый старт

Склонируй репозиторий и запусти:

    git clone <repo-url> && cd agent-container
    ./bootstrap.sh

`bootstrap.sh` последовательно:
1. Определяет ОС, CPU, RAM, GPU (NVIDIA/AMD/CPU).
2. Спрашивает про `web-search`, 3D-инструмент (TripoSG / Spellcast3D / нет) и модификации (`voice`, `video`, `avatar-vtube`).
3. Если `video` включён — предлагает выбрать `video.device` (`cuda` / `cpu`) с рекомендацией по GPU.
4. Сохраняет `configs/mods.yaml`.
5. С флагом `--up` — запускает `docker compose` с нужными профилями.

Неинтерактивный режим:

    ./bootstrap.sh --yes --mods voice,video --3d triposg --video-device cuda --up

Запуск стека (с проверкой ресурсов):

    python3 scripts/launch_stack.py --yes

Редактор настроек (без перезапуска `bootstrap`):

    python3 scripts/edit_config.py

---

## Режимы работы

### 1. Код-агент (`lcode`)

Запуск контейнера `agent` — внутри `lcode` с Ollama. Изоляция: `user: "1000:1000"`, `read_only: true`, `cap_drop: ALL`.

    docker compose up -d agent
    docker exec -it agent bash
    lcode --model qwen2.5:3b

### 2. Голосовой диалог (STT → LLM → TTS)

Запись с микрофона на хосте (`record_mic.py`), обработка в контейнере `voice` (`main.py`), воспроизведение ответа (`ffplay` в контейнере или `play_answer.py` на хосте).

Терминал 1 — контейнер:

    docker exec -it voice python3 main.py

Терминал 2 — запись на хосте:

    source ~/.venv/voice/bin/activate
    python3 scripts/record_mic.py

Переключение персонажей:

    voice-robot       # алиас в ~/.bashrc (или python3 scripts/switch_persona.py robot)
    voice-companion
    voice-exit

### 3. Видео (ComfyUI + LingBot)

Запуск сервиса `video-nvidia` (CUDA) или `video-amd` (CPU/ROCm). `video/main.py` отправляет workflow в ComfyUI API (`POST /prompt`), ждёт результат, сохраняет `workspace/video.mp4`.

Выбрать профиль через bootstrap (`video.device = cuda` или `cpu`):

    python3 scripts/launch_stack.py --yes

Или вручную:

    docker compose --profile video-amd up -d
    docker exec -it video python3 /workspace/video/main.py

### 4. 3D (TripoSG / Spellcast3D)

Запуск сервиса `mod-3d-triposg` или `mod-3d-spellcast`. `3d/main.py` выбирает инструмент по `configs/mods.yaml` (`3d.tool`), проверяет CUDA и запускает `scripts.inference_triposg` через `subprocess`.

    docker compose --profile 3d-triposg up -d
    docker exec -it 3d-triposg python3 /3d/main.py

### 5. Демо-режим

См. раздел «Демо-режим».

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

## Модификации

Модификация voice — профиль `voice` — STT/TTS + диалог — требует Ollama; на Linux — PipeWire/Pulse.
Модификация video — профиль `video-nvidia` / `video-amd` — ComfyUI + LingBot — `video.device`: `cuda` / `cpu`.
Модификация 3d-triposg — профиль `3d-triposg` — TripoSG — требует CUDA ≥8GB; MIT.
Модификация 3d-spellcast — профиль `3d-spellcast` — Spellcast3D — AGPL-3.0; ~103GB диска.
Модификация avatar-vtube — профиль `avatar-vtube` — VTube Studio — P2.
Модификация web-search — поиск через Ollama API — флаг `features.web_search`.

Конфликты: `3d-triposg` ↔ `3d-spellcast` (взаимоисключающие). `edit_config.py` синхронизирует `3d.tool`.

Редактор настроек:

    python3 scripts/edit_config.py

Позволяет переключать модификации, менять `video.device`, `features.web_search`, синхронизирует `3d.tool` — без перезапуска `bootstrap.sh`.

---

## Голосовой модуль

Стек: `faster-whisper` (STT) + `Qwen3-TTS-streaming` (TTS) + Ollama (LLM).

- `mods/voice/stt.py` — распознавание (faster-whisper).
- `mods/voice/tts.py` — синтез с клонированием (`x_vector_only_mode=True`, чтобы обойти неточный `ref_text`).
- `mods/voice/dialog.py` — запрос к Ollama (`host.docker.internal:11434`).
- `mods/voice/main.py` — цикл: ждёт `workspace/mic.wav` → STT → LLM → TTS → `workspace/answer.wav` → `ffplay`.
- `mods/voice/personas.yaml` — два персонажа (Робот, Аска), `system_prompt`, `voice_ref`, `voice_text`.
- `scripts/record_mic.py` — запись на хосте (Enter — начать/стоп, до 60 сек, атомарная запись).
- `scripts/switch_persona.py` + алиасы (`voice-robot`, `voice-companion`, `voice-exit`).

Важно: `voice_text` в `personas.yaml` должен совпадать с тем, что реально сказано в `.wav`-референсе. Если нет — используйте `x_vector_only_mode=True` (уже в `tts.py`).

---

## Видео-модуль

Стек: `ComfyUI` + `ComfyUI_Rebels_LingBot` + `LingBot 1.3B` (T2V).

- `dockerfiles/Dockerfile.video` — `ARG BACKEND=cu130|rocm7.2`, ставит `libatomic1`, `ComfyUI_Rebels_LingBot`, папки под модели.
- `docker-compose.yml` — `video-nvidia` (CUDA) и `video-amd` (ROCm/CPU), `VIDEO_DEVICE`, порт `8188`.
- `video/main.py` — читает `workspace/video_prompt.txt`, формирует workflow (`LingBotLoader` → `LingBotTextEncode` → `LingBotSampler` → `CreateVideo` → `SaveVideo`), отправляет в ComfyUI API, ждёт, сохраняет `workspace/video.mp4`.
- `video/workflow_lingbot.json` — UI-формат (для экспорта API-формата через веб-интерфейс).

Авто-выбор `device`: `detect_hardware` → `bootstrap.py`/`launch_stack.py` рекомендуют `cuda` для NVIDIA, `cpu` для AMD/CPU; можно переопределить `--video-device`.

Ограничения: на AMD Vega (ноутбук) ROCm нестабилен (GPU hang), CPU-режим очень медленный. Рекомендуется NVIDIA RTX 3070+.

---

## 3D-модуль

Стек: `TripoSG` (MIT) или `Spellcast3D` (AGPL-3.0).

- `dockerfiles/Dockerfile.3d` — `ARG TOOL=triposg|spellcast3d`, ставит `pyyaml`, `libglib2.0-0`/`libgl1`/`libsm6`/`libxext6`/`libxrender1`/`libxcb1`, клонирует `TripoSG`, фиксит `numpy==1.22.3`, ставит `diffusers>=0.31.0,<0.33.0`, `transformers>=4.46.0,<4.52.0`, `torchvision`.
- `docker-compose.yml` — `mod-3d-triposg` и `mod-3d-spellcast` с `args: TOOL`, volume `./3d:/3d`, `./workspace:/workspace`, `./configs:/workspace/configs`.
- `3d/main.py` — читает `configs/mods.yaml` (`3d.tool`), проверяет `DEVICE=cuda`, запускает `scripts.inference_triposg` через `subprocess` с `cwd="/3d/triposg"`.

Ограничения: TripoSG требует CUDA GPU ≥8GB VRAM. На AMD Vega — заглушка «требуется CUDA».

---

## Безопасность

- `agent` работает в контейнере: `user: "1000:1000"`, `read_only: true`, `cap_drop: ALL`, `tmpfs: /tmp, /run`.
- OpenShell (опционально): mTLS, egress-политика (только Ollama + `ollama.com`), Landlock/seccomp.
- Секреты: `OLLAMA_API_KEY` — в `.env` (не коммитить). `.gitignore` исключает `.env`, `*.key`, `workspace/`, `models/`, `*.wav`.

---

## Демо-режим

Для посторонних:

    ./demo.sh --max-requests 20 --max-minutes 10

Запускает только `agent` (без модификаций), лимитирует время. После лимита — `docker compose down`.

---

## Ограничения

- Видео на AMD Vega (ноутбук): ROCm нестабилен (GPU hang), CPU-режим очень медленный (таймаут). Рекомендуется NVIDIA RTX 3070+.
- 3D на AMD Vega: TripoSG требует CUDA — на Vega не запускается (заглушка «требуется CUDA»).
- Голос: запись с микрофона — на хосте (`record_mic.py`), обработка — в контейнере. Для других устройств — SSH/SCP или HTTP (P2).
- OpenShell 0.1.9: нет `--volume`, `host.docker.internal` не работает — используется IP хоста.

---

## Лицензии и зависимости

Проект распространяется под Apache 2.0 (см. `LICENSE`). Используются следующие проекты (с их лицензиями):

- lcode — `github.com/nasser1941/lcode` — MIT
- Ollama — `github.com/ollama/ollama` — MIT
- faster-whisper — `github.com/SYSTRAN/faster-whisper` — MIT
- Qwen3-TTS-streaming — `github.com/dffdeeq/Qwen3-TTS-streaming` — Apache 2.0 (форк Qwen3-TTS)
- ComfyUI — `github.com/comfyanonymous/ComfyUI` — GPL-3.0
- ComfyUI_Rebels_LingBot — `github.com/RealRebelAI/ComfyUI_Rebels_LingBot` — MIT (уточнить в репо)
- LingBot 1.3B — `huggingface.co/robbyant/lingbot-video-dense-1.3b` — Apache 2.0
- TripoSG — `github.com/VAST-AI-Research/TripoSG` — MIT
- Spellcast3D — `github.com/.../Spellcast3D` (уточнить) — AGPL-3.0
- OpenShell — `github.com/NVIDIA/OpenShell` — Apache 2.0

Важно: `ComfyUI` (GPL-3.0) и `Spellcast3D` (AGPL-3.0) — копроизводные лицензии. Они используются как отдельные процессы/контейнеры, не встраиваются в код проекта. Код проекта остаётся под Apache 2.0.

---

## Вклад и обратная связь

- Issues: баги и предложения — в GitHub Issues.
- Security: см. `SECURITY.md`.
- Pull Requests: приветствуются; для крупных изменений — сначала Issue.

---

## Благодарности

Спасибо авторам и мейнтейнерам проектов, перечисленных в разделе «Лицензии и зависимости». Без их работы этот проект был бы невозможен.