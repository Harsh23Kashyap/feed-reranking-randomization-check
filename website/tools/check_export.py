"""Accept an evidence card only if its hash, version, claim ids and arm values match the published data. Usage: python3 website/tools/check_export.py <card.json>"""
import hashlib
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)


def published():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    sys.exit("no published data.json")


def main(path):
    card = json.load(open(path))
    data = published()
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    problems = []
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("published data.json does not match its own hash")
    if card.get("schema") != 1:
        problems.append("schema is not 1")
    if card.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from the published data")
    if card.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    ids = card.get("claim_ids") or []
    if not ids or any(i not in claim_ids for i in ids):
        problems.append("claim_ids missing or not in claims.json")
    arms = {a["key"]: a for a in data["arms"]}
    arm = card.get("arm") or {}
    if arms.get(arm.get("key")) != arm:
        problems.append("arm values differ from the published data")
    elif arm["claim"] not in ids:
        problems.append("the arm's own claim id is not listed")
    if card.get("compared_with") not in (None, *[k for k in arms if k != arm.get("key")]):
        problems.append("compared_with is not the other arm")
    for p in problems:
        print("REJECT", p)
    if problems:
        sys.exit(1)
    print(f"ACCEPT evidence card for {arm['name']}: randomization p {arm['randomization_p']:.4f}, data {data['data_sha256'][:12]}")


if __name__ == "__main__":
    main(sys.argv[1])
