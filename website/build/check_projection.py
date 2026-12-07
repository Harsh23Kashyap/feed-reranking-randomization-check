"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    sys.path.insert(0, os.path.dirname(__file__))
    from project_data import arms_view
    if data.get("arms") != arms_view(PKG):
        problems.append("arms differ from results/")
    for arm in data.get("arms", []):
        shown = {
            "C1" if arm["key"] == "R" else "C2": [f"{arm['randomization_p']:.4f}", f"{arm['n_extreme']:,}", f"{arm['draws']:,}", f"{arm['n_participants']}", f"{arm['observed']:.2f}"],
            "C4": [f"{arm['classical_p']:.4f}", f"{arm['hc3_p']:.4f}"],
            "C7": [f"{arm['exposure_shift']:+.4f}" if arm["exposure_shift"] > 0 else f"{arm['exposure_shift']:.4f}"],
            "C8": [f"{arm['validator_p']:.4f}", f"{arm['validator_n_extreme']:,}"],
            "C11": [f"{v:.3f}" for v in arm["infeed"]],
            "C3": [f"{v:.4f}" for v in arm["band"]],
        }
        for cid, values in shown.items():
            for v in values:
                if v not in claims[cid]["display_values"]:
                    problems.append(f"{arm['key']}: shown value {v} not in {cid} display_values")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
