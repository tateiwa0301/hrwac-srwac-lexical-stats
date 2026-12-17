"""
record_environment.py
Record the computing environment and file fingerprints (SHA-256) so that a
run can be reproduced and checked later. Writes logs/environment.json.

Recorded: Python version, operating system, every installed package with its
version, the SHA-256 and size of each script in this folder (and of
requirements.txt / CHANGELOG.md), the git commit if this folder is a git
repository, and the SHA-256 and size of the input corpus files you pass.
Host names and user names are NOT recorded; only file base names are kept.

Usage:
    python record_environment.py --inputs hrWaC2.1.14.xml srWaC1.1.06.xml
"""

import argparse
import datetime
import glob
import hashlib
import json
import os
import platform
import subprocess
import sys
from importlib import metadata


def sha256(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            block = f.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def describe(path):
    return {"bytes": os.path.getsize(path), "sha256": sha256(path)}


def git_commit(folder):
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=folder,
                             capture_output=True, text=True, timeout=10)
        return out.stdout.strip() if out.returncode == 0 else None
    except Exception:
        return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inputs", nargs="*", default=[], help="corpus files to fingerprint")
    ap.add_argument("--out", default=os.path.join("logs", "environment.json"))
    args = ap.parse_args()

    files = sorted(glob.glob(os.path.join(here, "*.py")))
    for extra in ("requirements.txt", "CHANGELOG.md"):
        p = os.path.join(here, extra)
        if os.path.exists(p):
            files.append(p)

    data = {
        "recorded_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "python": sys.version,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "git_commit": git_commit(here),
        "packages": dict(sorted(
            (d.metadata["Name"], d.version) for d in metadata.distributions() if d.metadata["Name"])),
        "scripts": {os.path.basename(p): describe(p) for p in files},
        "inputs": {os.path.basename(p): describe(p) for p in args.inputs},
    }
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Recorded environment to {args.out}")
    for name, info in data["inputs"].items():
        print(f"  input {name}: {info['bytes']:,} bytes, sha256 {info['sha256']}")


if __name__ == "__main__":
    main()
