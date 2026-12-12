# -*- coding: utf-8 -*-
"""Independent, read-only verification used by the 2026-12-12 peer evaluation.

Does NOT execute target code and does NOT write into the target tree.
It only reads the target's report.json / lab truth / git objects.

Checks:
  1. recompute the 84-point truth consistency from lab/truth + 0.1.8 report.json
  2. resolve every evidence_id of the 0.1.8 conclusions against hits/records JSONL
  3. recompute B2 raw response sha256 from the committed blob (snapshot commit)
  4. check the 24 RUN meta five-piece + run_id uniqueness
  5. count md/json signoff mismatches

Usage: python verify.py [--root .] [--commit 0af2822]
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

BATCH_018 = {
    "bad01": "RUN-20261126-205219-3356097a",
    "bad02": "RUN-20261126-205330-232666b8",
    "bad03": "RUN-20261126-205405-21cf5a06",
    "bad04": "RUN-20261126-205537-e1152264",
    "good01": "RUN-20261126-205607-4cbacbdd",
    "good02": "RUN-20261126-205617-710b457d",
}


def recompute(root: Path) -> dict:
    per = {}
    total = {"PASS": 0, "FP": 0, "NOISE": 0, "MISS": 0, "TIER": 0}
    for sample, rid in BATCH_018.items():
        truth = json.loads((root / "lab" / "truth" / f"{sample}.json").read_text(encoding="utf-8"))["expected"]
        rep = json.loads((root / "evidence" / rid / "report.json").read_text(encoding="utf-8"))
        concl = {c["criterion_id"]: c for c in rep["conclusions"]}
        cnt = {k: 0 for k in total}
        for rule, exp in truth.items():
            c = concl.get(rule)
            if exp == "EXPECTED_HIT:CONFIRMED":
                if not c:
                    cnt["MISS"] += 1
                elif c["status"] == "已确认":
                    cnt["PASS"] += 1
                else:
                    cnt["TIER"] += 1
            elif exp == "EXPECTED_HIT:REVIEW":
                if not c:
                    cnt["MISS"] += 1
                elif c["status"] in ("已确认", "待复核"):
                    cnt["PASS"] += 1
                else:
                    cnt["TIER"] += 1
            elif exp == "EXPECTED_SILENT":
                if not c:
                    cnt["MISS"] += 1
                elif c["status"] == "无法判定" and not c.get("missing_evidence"):
                    cnt["PASS"] += 1
                elif c["status"] == "已确认":
                    cnt["FP"] += 1
                elif c["status"] == "待复核":
                    cnt["NOISE"] += 1
                else:
                    cnt["MISS"] += 1
        per[sample] = cnt
        for k in cnt:
            total[k] += cnt[k]
    return {"per_sample": per, "total": total,
            "passed": total["PASS"], "hard_errors": total["FP"] + total["MISS"] + total["TIER"]}


def resolve_evidence(root: Path) -> list:
    out = []
    for sample, rid in BATCH_018.items():
        ids = set()
        for name in ("channel_a/hits.jsonl", "channel_b/records.jsonl"):
            p = root / "evidence" / rid / name
            for line in p.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    ids.add(json.loads(line)["evidence_id"])
        rep = json.loads((root / "evidence" / rid / "report.json").read_text(encoding="utf-8"))
        cited = [eid for c in rep["conclusions"] for eid in c.get("evidence_ids", [])]
        out.append({"sample": sample, "cited": len(cited),
                    "missing": [e for e in cited if e not in ids]})
    return out


def blob_hash(root: Path, commit: str, rel: str) -> str | None:
    try:
        p = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{rel}"],
                           capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    if p.returncode != 0:
        return None
    return hashlib.sha256(p.stdout).hexdigest()


def verify_hashes(root: Path, commit: str) -> dict:
    ok = bad = 0
    for run_dir in sorted(glob.glob(str(root / "evidence" / "RUN-*"))):
        rec = Path(run_dir) / "channel_b" / "records.jsonl"
        if not rec.exists():
            continue
        for line in rec.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("kind") != "b2_response" or not r.get("raw_response_sha256"):
                continue
            rel = f"evidence/{Path(run_dir).name}/{r['raw_response_path']}"
            h = blob_hash(root, commit, rel)
            if h == r["raw_response_sha256"]:
                ok += 1
            else:
                bad += 1
    return {"blob_ok": ok, "blob_bad": bad, "commit": commit}


def meta_check(root: Path) -> dict:
    metas = []
    for p in sorted(glob.glob(str(root / "evidence" / "RUN-*" / "meta.json"))):
        metas.append(json.loads(Path(p).read_text(encoding="utf-8")))
    five = all(m.get("run_id") and m.get("apk_sha256") and m.get("rule_pack")
               and m.get("toolchain") and m.get("budget") is not None for m in metas)
    return {"runs": len(metas), "five_piece": five,
            "unique_run_id": len({m["run_id"] for m in metas})}


def signoff_mismatch(root: Path) -> dict:
    pending_json = []
    md_pending_but_json_signed = []
    for p in sorted(glob.glob(str(root / "evidence" / "RUN-*" / "report.json"))):
        rid = Path(p).parent.name
        rep = json.loads(Path(p).read_text(encoding="utf-8"))
        signed = [c for c in rep["conclusions"] if c.get("human_signoff") not in (None, "pending")]
        md = (Path(p).parent / "report.md").read_text(encoding="utf-8")
        if not signed:
            pending_json.append(rid)
        if signed and "人工签署：pending" in md:
            md_pending_but_json_signed.append(rid)
    return {"json_pending": pending_json,
            "md_pending_json_signed": md_pending_but_json_signed}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--commit", default="0af2822")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    result = {
        "truth_84": recompute(root),
        "evidence_resolution": resolve_evidence(root),
        "b2_blob_hash": verify_hashes(root, args.commit),
        "meta": meta_check(root),
        "signoff": signoff_mismatch(root),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
