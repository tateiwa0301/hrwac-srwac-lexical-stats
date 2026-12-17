"""
run_pipeline.py
Run the whole analysis in one go and keep a log of every step.

Steps (each writes logs/<step>.log with the command, start/end time and all
screen output):
  1 environment   record_environment.py   (versions, SHA-256 of scripts/inputs)
  2 freq_a        lemma_frequency_vert.py (corpus A)
  3 freq_b        lemma_frequency_vert.py (corpus B)
  4 classify      classify_differences.py
  5 plot_diff     plot_differences.py
  6 plot_share    plot_vocab_share.py
  7 verify        verify_calculations.py
At the end logs/pipeline_summary.json lists all steps and return codes.

Usage:
    python run_pipeline.py --hr hrWaC2.1.14.xml --sr srWaC1.1.06.xml
Results go to results/, logs to logs/ (change with --outdir / --logdir).
"""

import argparse
import datetime
import json
import os
import subprocess
import sys

import settings

HERE = os.path.dirname(os.path.abspath(__file__))


def now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def script(name):
    return os.path.join(HERE, name)


def run_step(name, cmd, logdir):
    log_path = os.path.join(logdir, f"{name}.log")
    started = now()
    print(f"\n=== {name} ===  {' '.join(cmd[1:])}", flush=True)
    with open(log_path, "w", encoding="utf-8") as log:
        log.write(f"# step: {name}\n# started: {started}\n# command: {' '.join(cmd)}\n\n")
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace")
        for line in proc.stdout:
            sys.stdout.write(line)
            log.write(line)
        rc = proc.wait()
        log.write(f"\n# finished: {now()}\n# return code: {rc}\n")
    return {"step": name, "command": " ".join(cmd), "started": started,
            "finished": now(), "return_code": rc, "log": log_path}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--hr", required=True, help="corpus A vertical file (Croatian)")
    ap.add_argument("--sr", required=True, help="corpus B vertical file (Serbian)")
    ap.add_argument("--outdir", default="results")
    ap.add_argument("--logdir", default="logs")
    ap.add_argument("--lemma-col", default="2")
    ap.add_argument("--tag-col", default="3")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    os.makedirs(args.logdir, exist_ok=True)
    py = sys.executable
    freq_a = os.path.join(args.outdir, "freq_hr_modern.csv")
    freq_b = os.path.join(args.outdir, "freq_sr_modern.csv")
    prefix = os.path.join(args.outdir, settings.FILE_PREFIX)
    table = prefix + "_all.csv"
    figs = os.path.join(args.outdir, "figures")
    cols = ["--lemma-col", args.lemma_col, "--tag-col", args.tag_col]

    steps = [
        ("environment", [py, script("record_environment.py"), "--inputs", args.hr, args.sr,
                         "--out", os.path.join(args.logdir, "environment.json")]),
        ("freq_a", [py, script("lemma_frequency_vert.py"), "--input", args.hr, "--output", freq_a] + cols),
        ("freq_b", [py, script("lemma_frequency_vert.py"), "--input", args.sr, "--output", freq_b] + cols),
        ("classify", [py, script("classify_differences.py"), "--a", freq_a, "--b", freq_b, "--prefix", prefix]),
        ("plot_diff", [py, script("plot_differences.py"), "--input", table, "--outdir", figs]),
        ("plot_share", [py, script("plot_vocab_share.py"), "--input", table, "--outdir", figs]),
        ("verify", [py, script("verify_calculations.py"), "--freq-a", freq_a, "--freq-b", freq_b,
                    "--table", table]),
    ]

    summary = {"started": now(), "steps": []}
    for name, cmd in steps:
        result = run_step(name, cmd, args.logdir)
        summary["steps"].append(result)
        if result["return_code"] != 0:
            print(f"\nStep '{name}' failed (return code {result['return_code']}). See {result['log']}")
            break
    summary["finished"] = now()
    summary["all_ok"] = len(summary["steps"]) == len(steps) and all(
        s["return_code"] == 0 for s in summary["steps"])
    with open(os.path.join(args.logdir, "pipeline_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    print("\nPIPELINE", "FINISHED OK" if summary["all_ok"] else "STOPPED WITH ERRORS",
          f"-> {args.logdir}/pipeline_summary.json")
    sys.exit(0 if summary["all_ok"] else 1)


if __name__ == "__main__":
    main()
