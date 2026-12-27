#!/usr/bin/env python3
# переключение персонажа: switch_persona.py robot|companion|exit
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent.parent / "workspace"


def main():
    if len(sys.argv) < 2:
        print("использование: switch_persona.py <robot|companion|exit>")
        return 1
    cmd = sys.argv[1]
    if cmd not in ("robot", "companion", "exit"):
        print(f"неизвестно: {cmd}. варианты: robot, companion, exit")
        return 1
    (WORKSPACE / "voice_cmd.txt").write_text(f"/{cmd}")
    print(f"команда отправлена: /{cmd}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())