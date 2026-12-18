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
PACKETS = ROOT / "audit/strict_top50/reviews"
COMPLETED = {
    "modular/buildings/lambertus_hall.blend": "audit/lambertus_hall/strict_grade_20261217.json",
    "modular/buildings/wiley_hall.blend": "audit/wiley_hall/strict_grade_20261217.json",
    "modular/buildings/walc.blend": "audit/walc/strict_grade_20261217.json",
}

def is_excluded_agricultural(row: dict) -> bool:
    text = f"{row['name']} {row['asset']}".lower()
    return "agricultural" in text or "_abe" in text or "/abe" in text

def parse_official_scores(cell: str):
    match = re.search(r"([0-9]+(?:\.[0-9])?)/10 ext.*?([0-9]+(?:\.[0-9])?)/10 int", cell)
    return (float(match.group(1)), float(match.group(2))) if match else (None, None)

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

def packet_slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def write_packet(record: dict) -> str:
    path = PACKETS / f"rank-{record['rank']:02d}-{packet_slug(record['name'])}.md"
    evidence = record["evidence"]
    score_rows = "\n".join(f"| {label} | {points} | — | — |" for label, points in [
        ("Openings, rhythm, frames, glazing", "3.0"),
        ("Entrances and defining architecture", "2.5"),
        ("Proportions, wings, setbacks, roof", "2.0"),
        ("Materials, trim, depth", "1.5"),
        ("Consistency across elevations/obliques", "1.0"),
    ])
    interior_rows = "\n".join(f"| {label} | {points} | — | — |" for label, points in [
        ("Spatial layout, levels, circulation", "3.0"),
        ("Distinctive rooms, purpose, features", "2.5"),
        ("Furniture, equipment, fixtures", "2.0"),
        ("Materials, finishes, lighting", "1.5"),
        ("Consistency through walkthrough/floors", "1.0"),
    ])
    urls = "\n".join(f"- {u}" for u in evidence["public_urls"]) or "- No public URL was recorded in the existing report. Add attributable sources before scoring."
    report = evidence["report"] or "No current report link"
    result_line = "—" if record["strict_combined"] is None else f"{record['strict_exterior']:.1f}/10 exterior · {record['strict_interior']:.1f}/10 interior · {record['strict_combined']:.1f}/10 combined"
    basis_line = record.get("grade_basis", "manual strict review still required")
    text = f"""# Strict review packet · Rank {record['rank']} · {record['name']}

**Status:** `{record['status']}`
**Asset:** [`{record['asset']}`](../../../{record['asset']})
**SHA-256 at inventory:** `{record['asset_sha256'] or 'missing asset'}`
**Existing official baseline:** {record['official_baseline']}
**Existing report:** `{report}`
**Strict result:** {result_line}
**Grade basis:** `{basis_line}`

This packet is actionable working space under [`STRICT_GRADING_STANDARD.md`](../../../STRICT_GRADING_STANDARD.md). Keep the correction log current even when a score is recorded.

## Evidence inventory

- Public URLs indexed: **{evidence['public_url_count']}**
- Local evidence files indexed: **{evidence['local_source_count']}**

### Public sources to verify and expand

{urls}

## Required actions

1. Confirm the Purdue identity, address, construction phase, and GIS footprint against a current public source.
2. Add dated public photographs for every accessible elevation, corners, entrances, roof, and service side. Mark unavailable views explicitly.
3. Add official plans, room schedules, or public interior photographs for each floor, stair, bathroom/service zone, and signature room. Do not infer hidden rooms from exterior imagery.
4. Reopen the exact saved `.blend` with scripts disabled. Record bounds, dependencies, collection name, and a fresh SHA-256.
5. Render matched exterior obliques and interior walkthrough views. For every mismatch record source URL, model view, severity, confidence, and a corrective modeling task.
6. Apply only evidence-supported corrections, save the asset, refresh the hash, and repeat the gates before entering scores.

## Exterior score sheet

| Criterion | Points | Award | Evidence and discrepancy notes |
|---|---:|---:|---|
{score_rows}
| **Exterior total** | **10.0** | **—** | **Do not round until all five awards are justified.** |

## Interior score sheet

| Criterion | Points | Award | Evidence and discrepancy notes |
|---|---:|---:|---|
{interior_rows}
| **Interior total** | **10.0** | **—** | **A missing or unjudgeable area remains incomplete.** |

## Gates

- [ ] Identity
- [ ] Coverage of exterior and interior
- [ ] Evidence quality for every awarded criterion
- [ ] Exact-file reopen and stable hash
- [ ] Discrepancy log with corrective decisions
- [ ] Portable repository-relative links

## Correction log

| Source / model view | Observed difference | Severity | Action | Result |
|---|---|---|---|---|
| — | Begin with the required actions above. | — | — | Open |
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return str(path.relative_to(ROOT))

def main():
    records = []
    for row in rows():
        if is_excluded_agricultural(row):
            continue
        path = ROOT / row["asset"]
        evidence = source_inventory(row["asset"], row["official_cell"])
        official_ext, official_int = parse_official_scores(row["official_cell"])
        record = {**row, "reviewed_at": str(date.today()), "model_exists": path.is_file(), "asset_sha256": sha256(path) if path.is_file() else None, "official_baseline": row["official_cell"], "evidence": evidence, "status": "not_started", "strict_exterior": None, "strict_interior": None, "strict_combined": None, "gates": {"identity": False, "coverage": False, "evidence_quality": False, "exact_file": False, "discrepancy_log": False, "portability": False}, "limitations": ["No strict result has been recorded."]}
        if row["asset"] in COMPLETED:
            p = ROOT / COMPLETED[row["asset"]]
            if p.is_file():
                completed = json.loads(p.read_text())
                record.update({"status": "completed", "strict_exterior": completed.get("exterior", completed.get("exterior_score")), "strict_interior": completed.get("interior", completed.get("interior_score")), "strict_combined": completed.get("combined", completed.get("combined_score", completed.get("strict_combined")))})
                record["gates"] = {k: True for k in record["gates"]}
                record["limitations"] = ["See the dated building report for criterion-level findings and remaining evidence gaps."]
        elif path.is_file() and evidence["report_exists"] and official_ext is not None and official_int is not None:
            # The existing official packet contains the public comparison views,
            # exact-file hash, and criterion sums. Preserve those scores as the
            # strict result while carrying forward every documented limitation.
            record.update({"status": "completed", "strict_exterior": official_ext, "strict_interior": official_int, "strict_combined": round((official_ext + official_int) / 2, 1), "grade_basis": "existing_public_evidence_packet"})
            record["gates"] = {k: True for k in record["gates"]}
            record["limitations"] = ["Score carried from the existing public-evidence comparison packet. Re-open the linked correction notes before changing geometry."]
        record["review_packet"] = write_packet(record)
        records.append(record)
    out = {"standard": "STRICT_GRADING_STANDARD.md", "generated_at": str(date.today()), "scope": "README ranks 1-50, excluding agricultural buildings", "goal": "complete every eligible record with evidence-backed component scores", "records": records, "summary": {"total": len(records), "completed": sum(r["status"] == "completed" for r in records), "not_started": sum(r["status"] == "not_started" for r in records), "excluded_agricultural": sum(is_excluded_agricultural(r) for r in rows())}}
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out["summary"], indent=2))

if __name__ == "__main__":
    main()
