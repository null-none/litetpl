import time
import subprocess
from pathlib import Path

WATCH_DIRS = [Path("templates"), Path(".")]
EXTS = {".html", ".py"}

def snapshot():
    out = {}
    for d in WATCH_DIRS:
        if not d.exists():
            continue
        for p in d.rglob("*"):
            if p.is_file() and p.suffix in EXTS and "output" not in p.parts:
                out[str(p)] = p.stat().st_mtime
    return out

prev = snapshot()
print("Watch mode started (Ctrl+C to stop)")

while True:
    time.sleep(0.5)
    cur = snapshot()
    if cur != prev:
        print("Changes detected -> rebuild")
        subprocess.run(["python", "example.py"], check=False)
        prev = cur