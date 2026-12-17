"""
redact_logs.py
Make copies of log files that are safe to publish: personal parts are replaced.

Replaced:
  * Windows / macOS / Linux home paths  (C:\\Users\\name -> C:\\Users\\<USER>, /Users/name, /home/name)
  * e-mail addresses                    -> <EMAIL>
  * any extra strings you pass with --also (e.g. your user name, your real name)
The originals are never changed. Read the redacted copies yourself before
publishing: automatic redaction can miss things (names in file paths of
other folders, tokens, URLs with personal ids).

Usage:
    python redact_logs.py logs --outdir logs_public --also ice_0
"""

import argparse
import os
import re

PATTERNS = [
    (re.compile(r"([A-Za-z]:\\Users\\)[^\\\s\"']+"), r"\1<USER>"),
    (re.compile(r"(/Users/)[^/\s\"']+"), r"\1<USER>"),
    (re.compile(r"(/home/)[^/\s\"']+"), r"\1<USER>"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "<EMAIL>"),
]
TEXT_EXT = {".log", ".txt", ".json", ".csv", ".md"}


def redact(text, extras):
    n = 0
    for pat, repl in PATTERNS:
        text, k = pat.subn(repl, text)
        n += k
    for s in extras:
        if s:
            k = text.count(s)
            text = text.replace(s, "<REDACTED>")
            n += k
    return text, n


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+", help="log files or folders")
    ap.add_argument("--outdir", default="logs_public")
    ap.add_argument("--also", nargs="*", default=[], help="extra strings to remove")
    args = ap.parse_args()

    files = []
    for p in args.paths:
        if os.path.isdir(p):
            for root, _, names in os.walk(p):
                files += [os.path.join(root, n) for n in names
                          if os.path.splitext(n)[1].lower() in TEXT_EXT]
        else:
            files.append(p)

    for path in files:
        with open(path, encoding="utf-8", errors="replace") as f:
            text = f.read()
        new, n = redact(text, args.also)
        rel = os.path.basename(path) if not os.path.isdir(args.paths[0]) else os.path.relpath(path, args.paths[0])
        dest = os.path.join(args.outdir, rel)
        os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
        with open(dest, "w", encoding="utf-8") as f:
            f.write(new)
        print(f"{path} -> {dest}   ({n} replacements)")
    print(f"\nDone. Now READ the files in {args.outdir} before publishing.")


if __name__ == "__main__":
    main()
