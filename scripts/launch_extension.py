"""Run the sealed extension once and keep a gzip receipt of the call."""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
from prt import integrity  # noqa: E402

receipt = os.path.join(PKG, "results", "extension-receipt.json.gz")
if os.path.exists(receipt):
    sys.exit(f"refusing to overwrite {receipt}")
python = os.path.join(PKG, "environment", ".venv", "bin", "python")
data = os.path.join(PKG, "private", "data", "dryad-hmgqnk9tj")
rec = integrity.run_with_receipt(
    [python, os.path.join(PKG, "scripts", "run_extension.py")], receipt, cwd=PKG, timeout=1800,
    env={"PATH": "/usr/bin:/bin"},
    inputs=[os.path.join(data, n) for n in ("political_infeed.csv", "pre.csv", "post.csv", "daily_stats.csv")])
print(rec["returncode"], rec["seconds"])
print(rec["stdout"][-2000:], rec["stderr"][-2000:])
sys.exit(0 if rec["returncode"] == 0 else 1)
