#!/usr/bin/env python3
# оркестрация: STT -> LLM -> TTS
import requests


# адрес ollama на хосте (в контейнере используем IP, не host.docker.internal)
OLLAMA_URL = "http://host.docker.internal:11434/v1/chat/completions"


def ask_llm(text, system_prompt, model="qwen2.5:3b"):
    r = requests.post(
        OLLAMA_URL,
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text},
            ],
        },
        timeout=120,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]