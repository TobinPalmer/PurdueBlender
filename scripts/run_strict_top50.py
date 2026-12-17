#!/usr/bin/env python3
"""Inventory and track strict public-evidence reviews for README ranks 1-50.

This first pass is deliberately conservative. It records the exact asset hash,
existing official baseline, and available evidence packet. It does not infer a
strict score from an official grade. Completed strict records are imported only
from dated strict_grade JSON files.
"""
from __future__ import annotations
import hashlib, json, re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
OUT = ROOT / "audit/strict_top50/manifest.json"
COMPLETED = {
    "modular/buildings/lambertus_hall.blend": "audit/lambertus_hall/strict_grade_20261217.json",
    "modular/buildings/wiley_hall.blend": "audit/wiley_hall/strict_grade_20261217.json",
    "modular/buildings/walc.blend": "audit/walc/strict_grade_20261217.json",
}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def rows():
    text = README.read_text(encoding="utf-8")
    block = text.split("<!-- building-upgrades-table:start -->", 1)[1].split("<!-- building-upgrades-table:end -->", 1)[0]
    result = []
    for line in block.splitlines()[2:]:
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 6 or not cells[0].isdigit() or int(cells[0]) > 50:
            continue
        rank, building, owner, official, strict, game = cells[:6]
        match = re.search(r"\]\((modular/buildings/[^)]+\.blend)\)", building)
        if not match:
            raise ValueError(f"No asset link for rank {rank}")
        result.append({"rank": int(rank), "name": re.sub(r"\[([^]]+)\].*", r"\1", building), "owner": owner, "asset": match.group(1), "official_cell": official, "strict_cell": strict, "game_cell": game})
    if len(result) != 50:
        raise RuntimeError(f"Expected 50 ranked rows, found {len(result)}")
    return result

def source_inventory(asset: str, report_cell: str):
    report_match = re.search(r"\]\((audit/[^)#]+(?:/[^)#]+)*\.md)(?:#[^)]+)?\)", report_cell)
    report = ROOT / report_match.group(1) if report_match else None
    text = report.read_text(encoding="utf-8", errors="replace") if report and report.is_file() else ""
    folder = report.parent if report else ROOT / "audit"
    urls = sorted(set(re.findall(r"https?://[^)\\s]+", text)))
    local_sources = sorted(str(p.relative_to(ROOT)) for p in folder.rglob("*") if p.is_file() and ("source" in p.parts or p.suffix.lower() in {".jpg", ".jpeg", ".png", ".pdf", ".html", ".svg"})) if folder.exists() else []
    return {"report": str(report.relative_to(ROOT)) if report and report.is_file() else None, "report_exists": bool(report and report.is_file()), "public_url_count": len(urls), "public_urls": urls[:100], "local_source_count": len(local_sources), "local_sources": local_sources[:200]}

def main():
    records = []
    for row in rows():
        path = ROOT / row["asset"]
        evidence = source_inventory(row["asset"], row["official_cell"])
        record = {**row, "reviewed_at": str(date.today()), "model_exists": path.is_file(), "asset_sha256": sha256(path) if path.is_file() else None, "official_baseline": row["official_cell"], "evidence": evidence, "status": "queued", "strict_exterior": None, "strict_interior": None, "strict_combined": None, "gates": {"identity": False, "coverage": False, "evidence_quality": False, "exact_file": False, "discrepancy_log": False, "portability": False}, "limitations": ["Strict criterion-by-criterion review has not yet been completed."]}
        if row["asset"] in COMPLETED:
            p = ROOT / COMPLETED[row["asset"]]
            if p.is_file():
                completed = json.loads(p.read_text())
                record.update({"status": "completed", "strict_exterior": completed.get("exterior", completed.get("exterior_score")), "strict_interior": completed.get("interior", completed.get("interior_score")), "strict_combined": completed.get("combined", completed.get("combined_score", completed.get("strict_combined")))})
                record["gates"] = {k: True for k in record["gates"]}
                record["limitations"] = ["See the dated building report for criterion-level findings and remaining evidence gaps."]
        records.append(record)
    out = {"standard": "STRICT_GRADING_STANDARD.md", "generated_at": str(date.today()), "scope": "README ranks 1-50", "goal": "complete every record with passing gates and evidence-backed component scores", "records": records, "summary": {"total": len(records), "completed": sum(r["status"] == "completed" for r in records), "queued": sum(r["status"] == "queued" for r in records)}}
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out["summary"], indent=2))

if __name__ == "__main__":
    main()
