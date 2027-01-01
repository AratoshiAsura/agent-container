#!/usr/bin/env python3
import json
import sys
import zipfile
from pathlib import Path

def parse_session(data):
    # структура может быть разной; берём messages/session/title
    title = data.get("title") or data.get("name") or "untitled"
    msgs = data.get("messages") or data.get("chat_messages") or []
    lines = [f"# {title}\n"]
    for m in msgs:
        role = m.get("role") or m.get("sender") or "?"
        content = m.get("content") or m.get("text") or ""
        if isinstance(content, list):
            content = "\n".join(str(x.get("text", "")) for x in content if isinstance(x, dict))
        lines.append(f"## {role}\n\n{content}\n")
    return "\n".join(lines)

def main(zip_path, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as z:
        for name in z.namelist():
            if name.startswith("chat_sessions/") and name.endswith(".json"):
                data = json.loads(z.read(name))
                md = parse_session(data)
                fname = Path(name).stem + ".md"
                (out_dir / fname).write_text(md, encoding="utf-8")
                print(f"ok: {fname}")
    print(f"done → {out_dir}")

if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
