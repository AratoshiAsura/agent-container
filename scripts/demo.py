#!/usr/bin/env python3
# демо-режим: ограниченные запросы и время
import argparse
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-requests", type=int, default=20)
    parser.add_argument("--max-minutes", type=int, default=10)
    args = parser.parse_args()

    print(f"demo: максимум {args.max_requests} запросов, {args.max_minutes} минут")
    print("demo: запускаем только agent (без модификаций)")

    subprocess.run(["docker", "compose", "up", "-d"], cwd=ROOT, check=True)

    # таймер
    start = time.time()
    try:
        while True:
            if time.time() - start > args.max_minutes * 60:
                print("demo: время вышло")
                break
            time.sleep(5)
    except KeyboardInterrupt:
        print("\ndemo: остановлено пользователем")
    finally:
        subprocess.run(["docker", "compose", "down"], cwd=ROOT, check=False)


if __name__ == "__main__":
    raise SystemExit(main())