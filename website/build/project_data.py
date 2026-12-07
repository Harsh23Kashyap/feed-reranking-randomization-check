"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


ARM_NAMES = {"R": "Reduced exposure", "I": "Increased exposure"}
CLAIM_OF = {"R": "C1", "I": "C2"}


def arms_view(pkg):
    ext = json.load(open(os.path.join(pkg, "results", "extension", "extension.json")))
    val = json.load(open(os.path.join(pkg, "results", "extension-validation.json")))
    assert ext["primary_verdict"] == "supported"
    band = ext["band"]
    out = []
    for key in ("R", "I"):
        a = ext["arms"][key]
        out.append({
            "key": key,
            "name": ARM_NAMES[key],
            "claim": CLAIM_OF[key],
            "n_participants": a["n_participants"],
            "observed": round(a["randomization"]["observed"], 2),
            "draws": a["randomization"]["draws"],
            "n_extreme": a["randomization"]["n_extreme"],
            "randomization_p": round(a["randomization"]["p_value"], 4),
            "classical_p": round(a["classical_p"], 4),
            "hc3_p": round(a["hc3_p"], 4),
            "exposure_shift": round(a["exposure"]["shift"], 4),
            "infeed": [round(a["infeed"][k], 3) for k in ("estimate", "conf_low", "conf_high")],
            "validator_p": round(val["recomputed"]["primary_endpoint"][key], 4),
            "validator_n_extreme": val["recomputed"]["n_extreme"][key],
            "band": [round(0.05 - band, 4), round(0.05 + band, 4)],
        })
    return out


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["arms"] = arms_view(PKG)
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
