"""Interior status report for the Rossen second-pass batch.

python audit/second_pass_rossen_next30/tools/interior_report.py [--check]

Regenerates audit/second_pass_rossen_next30/interior_status.md and interior_status.json:
one row per registry building plus the blocked (skipped) buildings. It answers
"which Rossen buildings do not have an interior done".

Background: user instruction 2026-12-07 01:15 EST. Every agent launched after wave 1
works only on the exterior (AGENT_BRIEF.md section 1.6) and records the interior it
finds in status.json "interior_status". The ten wave-1 buildings keep interior scope
(section 1.5) and are scored on it.

Sources, best first:
  inspected  status.json "interior_status" recorded by the building agent from cutaway
             renders (final when checked_revision == final_revision, else provisional).
  reviewed   wave-1 interior scores from the independent reviews in status.json.
  estimate   interior-keyword count in the master modular/manifest.json object names for
             the asset, plus interior remarks in the root README building tables.
             Not inspected; can be wrong in both directions.

Writes only the two report files (nothing with --check).
"""
import datetime
import json
import os
import re
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
BATCH = os.path.dirname(TOOLS)
ROOT = os.path.dirname(os.path.dirname(BATCH))
OUT_MD = os.path.join(BATCH, "interior_status.md")
OUT_JSON = os.path.join(BATCH, "interior_status.json")

LEVELS = ["none", "placeholder", "partial", "complete"]

# Object-name tokens that almost always mean interior content.
STRONG = {
    "interior", "int", "room", "rooms", "corridor", "corridors", "hallway", "lobby", "atrium",
    "foyer", "elevator", "auditorium", "classroom", "classrooms", "lecture", "office", "offices",
    "desk", "desks", "pew", "pews", "altar", "chancel", "nave", "ceiling", "partition",
    "partitions", "toilet", "restroom", "bed", "beds", "bunk", "bookshelf", "bookcase",
    "bookshelves", "stacks", "locker", "lockers", "cabinet", "cabinets", "sofa", "couch",
    "kitchen", "dining", "mezzanine", "lounge", "reception", "furniture", "carpet",
}
# Tokens that are often interior but also occur outside (entry stairs, plinth slabs,
# plaza tables and chairs).
WEAK = {
    "stair", "stairs", "stairwell", "stairway", "slab", "slabs", "floorplate", "chair", "chairs",
    "seat", "seats", "seating", "table", "tables", "shelf", "shelves",
}


def load_json(p):
    try:
        with open(p, encoding="utf-8-sig") as f:
            return json.load(f)
    except Exception:
        return None


def tokens(name):
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", name)
    return [t.lower() for t in re.split(r"[^A-Za-z]+", s) if t]


def manifest_index():
    m = load_json(os.path.join(ROOT, "modular", "manifest.json")) or {}
    by_file, by_coll = {}, {}
    for a in m.get("assets") or []:
        if a.get("file"):
            by_file[a["file"].replace("\\", "/").lower()] = a
        if a.get("collection"):
            by_coll[a["collection"]] = a
    return by_file, by_coll


def readme_rows():
    p = os.path.join(ROOT, "README.md")
    try:
        with open(p, encoding="utf-8-sig") as f:
            return [ln.rstrip("\n") for ln in f if ln.startswith("|")]
    except Exception:
        return []


def readme_interior_note(rows, asset):
    if not asset:
        return ""
    key = "(%s)" % asset.replace("\\", "/")
    notes = []
    for ln in rows:
        if key not in ln:
            continue
        for cell in ln.split("|"):
            for clause in re.split(r";|\. ", cell):
                c = clause.strip()
                if "interior" in c.lower() and c not in notes:
                    notes.append(c)
    return "; ".join(notes)[:220]


def _top(hits, n=4):
    return ", ".join("%s %d" % kv for kv in sorted(hits.items(), key=lambda kv: (-kv[1], kv[0]))[:n])


def estimate(asset_entry, building_name=""):
    if not asset_entry:
        return "unknown", "asset not in master manifest", 0, 0
    objs = asset_entry.get("objects") or []
    if len(objs) <= 3:
        return "unknown", ("master manifest lists only %d object(s) (joined mesh); names cannot "
                            "show whether it has an interior" % len(objs)), 0, 0
    own = set(tokens(building_name))  # ignore words from the building's own name ("Lounge")
    strong_set, weak_set = STRONG - own, WEAK - own
    strong = weak = 0
    s_hits, w_hits = {}, {}
    for o in objs:
        tk = set(tokens(o))
        s = tk & strong_set
        w = tk & weak_set
        if s:
            strong += 1
            for t in s:
                s_hits[t] = s_hits.get(t, 0) + 1
        elif w:
            weak += 1
            for t in w:
                w_hits[t] = w_hits.get(t, 0) + 1
    if strong >= 15:
        level = "partial"
    elif strong >= 1:
        level = "placeholder"
    else:
        level = "none"  # at most ambiguous names (entry stairs, plinth slabs, plaza furniture)
    parts = ["%d of %d objects have interior names%s" % (
        strong, len(objs), (" (%s)" % _top(s_hits)) if s_hits else "")]
    if weak:
        parts.append("%d ambiguous (%s)" % (weak, _top(w_hits, 3)))
    return level, "; ".join(parts), strong, weak


def review_interior(status):
    revs = status.get("reviews") or []
    scores = [(r.get("revision"), r.get("interior_score"), r.get("type"), r.get("interior_accepted"))
              for r in revs if isinstance(r.get("interior_score"), (int, float))]
    if not scores:
        return None
    best = max(s[1] for s in scores)
    last = scores[-1]
    acc = any(s[3] for s in scores if (s[2] or "").startswith("confirm"))
    return {"best": best, "last": last[1], "last_revision": last[0], "count": len(scores),
            "confirmed_accepted": acc}


def build_rows():
    reg = load_json(os.path.join(BATCH, "buildings.json")) or {}
    default_mode = reg.get("mode_default", "exterior_only")
    by_file, by_coll = manifest_index()
    rd = readme_rows()
    rows = []
    for b in reg.get("buildings") or []:
        bid = b["building_id"]
        asset = b.get("asset") or ""
        mode = b.get("mode") or default_mode
        st = load_json(os.path.join(ROOT, "audit", bid, "second_pass", "status.json")) or {}
        rel = asset[len("modular/"):] if asset.startswith("modular/") else asset
        ae = by_file.get(rel.lower()) or by_coll.get(b.get("collection") or "")
        e_level, e_summary, e_strong, e_weak = estimate(ae, b.get("name") or "")
        note = readme_interior_note(rd, asset)
        row = {
            "rank": b.get("rank"), "building_id": bid, "name": b.get("name") or bid, "mode": mode,
            "phase": st.get("phase", "not started"), "final_status": st.get("final_status"),
            "level": None, "source": None, "summary": "", "interior_score": None,
            "estimate_level": e_level, "estimate_summary": e_summary, "readme_note": note,
            "evidence": [],
        }
        ins = st.get("interior_status")
        rv = review_interior(st)
        if isinstance(ins, dict) and ins.get("level") in LEVELS:
            final = bool(st.get("final_revision")) and ins.get("checked_revision") == st.get("final_revision")
            row.update(level=ins["level"], source="inspected" + ("" if final else " (provisional)"),
                       summary=(ins.get("summary") or "")[:300], evidence=ins.get("evidence") or [],
                       checked_revision=ins.get("checked_revision"))
        if rv:
            row["interior_score"] = rv
            if row["level"] is None:
                row.update(level="scored", source="reviewed",
                           summary="interior best %.2f/10 (last %.2f on %s, %d reviews)%s" % (
                               rv["best"], rv["last"], rv["last_revision"], rv["count"],
                               "; confirmed >= bar" if rv["confirmed_accepted"] else ""))
        if row["level"] is None:
            lvl = e_level
            if lvl in ("unknown", "none") and re.search(r"schematic", note, re.I):
                lvl = "placeholder"  # README says a schematic interior exists
            row.update(level=lvl, source="estimate",
                       summary=e_summary + (("; README: " + note) if note else ""))
        rows.append(row)
    for s in reg.get("skipped") or []:
        rows.append({
            "rank": s.get("rank"), "building_id": None, "name": s.get("name"), "mode": "blocked",
            "phase": "blocked", "final_status": None, "level": "unknown", "source": "blocked",
            "summary": "asset unavailable: " + (s.get("reason") or "")[:160], "interior_score": None,
            "estimate_level": None, "estimate_summary": "", "readme_note": "", "evidence": [],
        })
    rows.sort(key=lambda r: (r["rank"] is None, r["rank"] or 0))
    return reg, rows


def is_done(r):
    if r["source"] == "reviewed":
        return bool(r["interior_score"] and r["interior_score"].get("confirmed_accepted"))
    return r["level"] == "complete" and r["source"].startswith("inspected")


def esc(s):
    return str(s or "").replace("|", "/").replace("\n", " ")


def render_md(reg, rows, now):
    n = len(rows)
    by_src = {}
    for r in rows:
        k = r["source"].split(" ")[0]
        by_src[k] = by_src.get(k, 0) + 1
    by_level = {}
    for r in rows:
        by_level[r["level"]] = by_level.get(r["level"], 0) + 1
    done = [r for r in rows if is_done(r)]
    out = []
    out.append("# Interior status: Rossen second-pass batch\n")
    out.append("Generated %s by [tools/interior_report.py](tools/interior_report.py). "
               "Do not edit by hand; rerun the tool.\n" % now)
    out.append("**Rule (user, 2026-12-07 01:15 EST):** every agent launched after wave 1 works only "
               "on the exterior ([AGENT_BRIEF.md](AGENT_BRIEF.md) section 1.6) and records which interior "
               "the building has. The ten wave-1 buildings started with interior scope (section 1.5) and "
               "are scored on it. Exterior-only buildings keep whatever interior objects they already "
               "had; nobody reviews or improves them.\n")
    out.append("**Levels:** `none` = no interior geometry. `placeholder` = slabs, backing planes or a "
               "few generic pieces. `partial` = some real rooms or furniture, but incomplete. "
               "`complete` = a full, source-backed interior. `scored` = wave-1 interior review score. "
               "`unknown` = not checked.\n")
    out.append("**Sources:** `inspected` = recorded by the building agent from cutaway renders "
               "(`provisional` until its final revision). `reviewed` = independent interior reviews "
               "(wave 1). `estimate` = interior-sounding object names in the master "
               "`modular/manifest.json` plus root README remarks. Estimates are not inspected and "
               "can be wrong.\n")
    out.append("## Summary\n")
    out.append("- Buildings listed: %d (including %d blocked)." % (n, by_src.get("blocked", 0)))
    out.append("- Sources: inspected %d, reviewed %d, estimate only %d." % (
        by_src.get("inspected", 0), by_src.get("reviewed", 0), by_src.get("estimate", 0)))
    out.append("- Levels: " + ", ".join("%s %d" % (k, by_level[k]) for k in
                                         ["none", "placeholder", "partial", "complete", "scored", "unknown"]
                                         if by_level.get(k)) + ".")
    out.append("- Interior done (inspected `complete`, or wave-1 interior confirmed at the bar): %d. "
               "**Every other building below does not have a finished interior.**\n" % len(done))
    out.append("## All buildings\n")
    out.append("| Rank | Building | Mode | Interior | Source | Notes |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    for r in rows:
        mode = {"exterior_only": "exterior only", "exterior_and_interior": "exterior + interior"}.get(
            r["mode"], r["mode"])
        out.append("| %s | %s | %s | %s | %s | %s |" % (
            r["rank"] if r["rank"] is not None else "-", esc(r["name"]), mode,
            ("**%s**" % r["level"]) if is_done(r) else r["level"], esc(r["source"]), esc(r["summary"])))
    out.append("")
    return "\n".join(out) + "\n"


def main():
    reg, rows = build_rows()
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    md = render_md(reg, rows, now)
    if "--check" in sys.argv:
        sys.stdout.write(md)
        return
    with open(OUT_MD + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    os.replace(OUT_MD + ".tmp", OUT_MD)
    with open(OUT_JSON + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"generated_at": now, "rows": rows}, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(OUT_JSON + ".tmp", OUT_JSON)
    lv = {}
    for r in rows:
        lv[r["level"]] = lv.get(r["level"], 0) + 1
    print("interior_report: %d rows; %s; wrote %s" % (
        len(rows), ", ".join("%s=%d" % kv for kv in sorted(lv.items())), os.path.relpath(OUT_MD, ROOT)))


if __name__ == "__main__":
    main()
