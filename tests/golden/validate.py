"""Validate the golden test files (format only; does not run any engine).

Usage: python tests/golden/validate.py
Exit code 0 = all files valid, 1 = errors found.
Standard library only.
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
CASES = HERE / "cases"

PREFIX_BY_FILE = {
    "zh.jsonl": "ZH",
    "ja.jsonl": "JA",
    "en.jsonl": "EN",
    "mix.jsonl": "MIX",
    "lid.jsonl": "LID",
    "cor.jsonl": "COR",
    "l3.jsonl": "L3",
}
LAYERS = {"L1", "L2", "L3"}
STATUSES = {"active", "pending", "retired"}
MODES = {"AUTO", "ZH", "JA", "EN"}
TASKS = {"translate", "style", "correct", "complete"}
TARGETS = {"ja", "en", "zh", "ja-plain", "ja-teinei", "ja-sonkei", "ja-kenjou", "ja-business"}
LANGS = {"zh", "ja", "en"}
ALLOWED_KEYS = {"id", "req", "layer", "status", "mode", "context", "input", "task", "target", "expect", "note"}

# kind -> (required params, layers it may be used in)
KINDS = {
    "top1": ({"text"}, {"L1", "L2"}),
    "in_top": ({"k", "any_of"}, {"L1", "L2"}),
    "not_in_top": ({"k", "text"}, {"L1", "L2"}),
    "ranked_above": ({"higher", "lower"}, {"L1", "L2"}),
    "langs_in_top": ({"k", "langs"}, {"L1", "L2"}),
    "raw_kept": ({"k"}, {"L1", "L2"}),
    "reference": ({"text"}, {"L3"}),
    "must_preserve": ({"terms"}, {"L3"}),
    "must_not_contain": ({"terms"}, {"L3"}),
}


def load_requirement_ids():
    text = (ROOT / "REQUIREMENTS.md").read_text(encoding="utf-8")
    return set(re.findall(r"\|\s*([A-Z]+-[A-Z]+-\d{2})\s*\|", text))


def check_case(case, prefix, req_ids, errors, where):
    def err(msg):
        errors.append(f"{where}: {msg}")

    extra = set(case) - ALLOWED_KEYS
    if extra:
        err(f"unknown fields {sorted(extra)}")
    for key in ("id", "req", "layer", "status", "input", "expect"):
        if key not in case:
            err(f"missing '{key}'")
    if errors and errors[-1].startswith(where + ": missing"):
        return

    if not re.fullmatch(rf"{prefix}-\d{{3}}", str(case["id"])):
        err(f"id '{case['id']}' must match {prefix}-NNN")
    if not isinstance(case["req"], list) or not case["req"]:
        err("req must be a non-empty list")
    else:
        for r in case["req"]:
            if r not in req_ids:
                err(f"requirement '{r}' not found in REQUIREMENTS.md")
    layer = case["layer"]
    if layer not in LAYERS:
        err(f"bad layer '{layer}'")
    if case["status"] not in STATUSES:
        err(f"bad status '{case['status']}'")
    if case["status"] in ("pending", "retired") and not case.get("note"):
        err(f"status '{case['status']}' needs a note explaining why")
    if "mode" in case and case["mode"] not in MODES:
        err(f"bad mode '{case['mode']}'")
    if not isinstance(case["input"], str) or not case["input"]:
        err("input must be a non-empty string")

    if layer == "L3":
        if case.get("task") not in TASKS:
            err(f"L3 case needs task in {sorted(TASKS)}")
        if case.get("target") not in TARGETS:
            err(f"L3 case needs target in {sorted(TARGETS)}")
        if "mode" in case:
            err("L3 case must not set mode")
    else:
        for key in ("task", "target"):
            if key in case:
                err(f"'{key}' is only for L3 cases")

    expect = case["expect"]
    if not isinstance(expect, list) or not expect:
        err("expect must be a non-empty list")
        return
    for i, a in enumerate(expect):
        kind = a.get("kind")
        if kind not in KINDS:
            err(f"expect[{i}]: unknown kind '{kind}'")
            continue
        required, layers = KINDS[kind]
        missing = required - set(a)
        if missing:
            err(f"expect[{i}] ({kind}): missing {sorted(missing)}")
        unknown = set(a) - required - {"kind"}
        if unknown:
            err(f"expect[{i}] ({kind}): unknown params {sorted(unknown)}")
        if layer in LAYERS and layer not in layers:
            err(f"expect[{i}]: kind '{kind}' not allowed in {layer}")
        if "k" in a and (not isinstance(a["k"], int) or a["k"] < 1):
            err(f"expect[{i}]: k must be a positive integer")
        for listkey in ("any_of", "terms", "langs"):
            if listkey in a and (not isinstance(a[listkey], list) or not a[listkey]):
                err(f"expect[{i}]: {listkey} must be a non-empty list")
        if "langs" in a and not set(a["langs"]) <= LANGS:
            err(f"expect[{i}]: langs must be within {sorted(LANGS)}")
    if layer == "L3" and not any(a.get("kind") == "reference" for a in expect):
        err("L3 case needs a 'reference' assertion")


def main():
    req_ids = load_requirement_ids()
    errors = []
    seen = {}
    counts = {}
    files = sorted(CASES.glob("*.jsonl"))
    for f in files:
        if f.name not in PREFIX_BY_FILE:
            errors.append(f"{f.name}: unexpected file (add it to PREFIX_BY_FILE)")
            continue
        prefix = PREFIX_BY_FILE[f.name]
        raw = f.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"{f.name}: must be UTF-8 without BOM")
        for n, line in enumerate(raw.decode("utf-8").splitlines(), 1):
            if not line.strip():
                continue
            where = f"{f.name}:{n}"
            try:
                case = json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"{where}: invalid JSON ({e})")
                continue
            if not isinstance(case, dict):
                errors.append(f"{where}: each line must be a JSON object")
                continue
            check_case(case, prefix, req_ids, errors, where)
            cid = case.get("id")
            if cid in seen:
                errors.append(f"{where}: duplicate id '{cid}' (first at {seen[cid]})")
            seen[cid] = where
            key = (case.get("layer"), case.get("status"))
            counts[key] = counts.get(key, 0) + 1

    for (layer, status), c in sorted(counts.items(), key=lambda x: (str(x[0][0]), str(x[0][1]))):
        print(f"{layer} {status}: {c}")
    print(f"files: {len(files)}, cases: {len(seen)}")
    if errors:
        print(f"\n{len(errors)} error(s):")
        for e in errors:
            print("  " + e)
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
