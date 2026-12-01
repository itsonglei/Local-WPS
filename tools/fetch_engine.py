"""Developer-only verified acquisition. No network dependency at runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "engine" / "upstream.lock.json"

def verify(path, asset):
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
            size += len(block)
    return size == asset["size"] and h.hexdigest() == asset["sha256"]

def acquire(asset, dest):
    dest.mkdir(parents=True, exist_ok=True)
    name = asset["name"]
    if Path(name).name != name or name in (".", ".."):
        raise ValueError("invalid asset name")
    out = dest / name
    if out.exists() and verify(out, asset):
        return out
    if out.exists():
        raise ValueError("Existing file failed verification; remove it before retrying")
    fd, raw = tempfile.mkstemp(dir=dest, suffix=".part")
    tmp = Path(raw)
    try:
        with os.fdopen(fd, "wb") as f, urllib.request.urlopen(asset["url"], timeout=60) as response:
            remaining = asset["size"]
            while True:
                block = response.read(1024 * 1024)
                if not block:
                    break
                remaining -= len(block)
                if remaining < 0:
                    raise ValueError("download exceeds locked size")
                f.write(block)
        if not verify(tmp, asset):
            raise ValueError("size or SHA-256 mismatch")
        os.replace(tmp, out)
        return out
    finally:
        tmp.unlink(missing_ok=True)

if __name__ == "__main__":
    assets = {a["name"]: a for a in json.loads(LOCK.read_text(encoding="utf-8"))["assets"]}
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("asset", choices=assets)
    p.add_argument("--dest", type=Path, default=ROOT / "vendor")
    args = p.parse_args()
    print(acquire(assets[args.asset], args.dest))
