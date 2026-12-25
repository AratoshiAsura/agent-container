#!/usr/bin/env python3
# оркестрация: STT -> LLM -> TTS
import requests

OLLAMA_URL = "http://192.168.0.48:11434/v1/chat/completions"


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
        timeout=60,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]