"""Clean rerun (stage 11): the sealed baseline and extension runners, unchanged, in the same locked
environment, with bytecode and user site off, into a new tree. Compares against the first run by the
PROTOCOL.md rerun tolerance and writes results/rerun.json. Refuses to overwrite anything.

The runners write to <their package>/results/, so they run from byte-identical copies of the sealed
files in private/rerun/clean-1/ (seal checked there), with the Dryad folder linked in read-only use.
"""
import json
import os
import shutil
import subprocess
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLKIT = os.path.abspath(os.path.join(PKG, "..", "..", "toolkit"))
TREE = os.path.join(PKG, "private", "rerun", "clean-1")
OUT = os.path.join(PKG, "results", "rerun")
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
EXCLUDED = {"seconds"}


def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in EXCLUDED:
                continue
            out.update(flatten(v, f"{prefix}.{k}" if prefix else k))
        return out
    if isinstance(obj, list):
        out = {}
        for i, v in enumerate(obj):
            out.update(flatten(v, f"{prefix}[{i}]"))
        return out
    return {prefix: obj}


def main():
    for p in (TREE, OUT, os.path.join(PKG, "results", "rerun.json")):
        if os.path.exists(p):
            sys.exit(f"refusing to overwrite {p}")
    seal = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    for rel in list(seal["files"]) + ["results/freeze.json", "scripts/run_baseline.py"]:
        os.makedirs(os.path.dirname(os.path.join(TREE, rel)), exist_ok=True)
        shutil.copy2(os.path.join(PKG, rel), os.path.join(TREE, rel))
    os.makedirs(os.path.join(TREE, "private", "data"))
    os.symlink(os.path.join(PKG, "private", "data", "dryad-hmgqnk9tj"), os.path.join(TREE, "private", "data", "dryad-hmgqnk9tj"))
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": TOOLKIT, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONNOUSERSITE": "1",
           "PYTHONHASHSEED": "0", "MPLCONFIGDIR": os.path.join(TREE, ".nocache")}
    commands, runs = [], []
    for script in ("scripts/run_baseline.py", "scripts/run_extension.py"):
        cmd = [PY, "-B", os.path.join(TREE, script)]
        t = time.time()
        r = subprocess.run(cmd, cwd=TREE, env=env, capture_output=True, text=True, timeout=1800)
        commands.append(" ".join(cmd))
        runs.append({"script": script, "exit_code": r.returncode, "seconds": round(time.time() - t, 1),
                     "stdout_tail": r.stdout[-500:], "stderr_tail": r.stderr[-500:]})
    pyc = [os.path.join(d, f) for d, _, fs in os.walk(TREE) for f in fs if f.endswith(".pyc")]
    os.makedirs(OUT)
    pairs = {"extension.json": ("results/extension/extension.json",), "polarization.json": ("results/baseline/polarization.json",)}
    compared, differences = [], []
    for name, (rel,) in pairs.items():
        new_path = os.path.join(TREE, rel)
        if not os.path.exists(new_path):
            differences.append(f"{rel}: not produced by the rerun")
            continue
        shutil.copy2(new_path, os.path.join(OUT, name))
        a, b = flatten(json.load(open(os.path.join(PKG, rel)))), flatten(json.load(open(new_path)))
        for k in sorted(set(a) | set(b)):
            compared.append(f"{rel}#{k}")
            if a.get(k) != b.get(k):
                differences.append(f"{rel}#{k}: first {a.get(k)} rerun {b.get(k)}")
    # protocol: in-feed coefficients within 1e-3 of the baseline
    ext = json.load(open(os.path.join(OUT, "extension.json"))) if os.path.exists(os.path.join(OUT, "extension.json")) else {}
    base = json.load(open(os.path.join(PKG, "results", "baseline", "polarization.json")))["rows"]
    infeed_vs_baseline = {}
    for row in base:
        if row["measure"] == "in-feed" and ext:
            gap = abs(ext["arms"][row["experiment"]]["infeed"]["estimate"] - row["estimate"])
            infeed_vs_baseline[row["experiment"]] = gap
            if gap > 1e-3:
                differences.append(f"in-feed {row['experiment']} differs from baseline by {gap}")
    if pyc:
        differences.append(f"{len(pyc)} bytecode files written in the rerun tree")
    differences += [f"{r['script']} exit {r['exit_code']}" for r in runs if r["exit_code"] != 0]
    rec = {"label": "clean rerun",
           "environment": "same locked venv (environment/uv.lock, no new build); python -B, PYTHONDONTWRITEBYTECODE=1, "
                          "PYTHONNOUSERSITE=1, minimal PATH; byte-identical copies of the sealed files in a new tree",
           "commands": commands, "runs": runs, "rerun_dir": "results/rerun",
           "compared": compared, "excluded_fields": sorted(EXCLUDED),
           "tolerances": {"randomization p, n_extreme, observed, classification, verdict": "exact (same seeds, same lockfile)",
                          "every other field": "exact", "in-feed vs baseline": 1e-3},
           "infeed_vs_baseline_gap": infeed_vs_baseline, "bytecode_files_written": len(pyc),
           "matched": not differences, "differences": differences}
    fd = os.open(os.path.join(PKG, "results", "rerun.json"), os.O_WRONLY | os.O_CREAT | os.O_EXCL)
    with os.fdopen(fd, "w") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "n_compared": len(compared), "differences": differences[:5]}))


if __name__ == "__main__":
    main()
