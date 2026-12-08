"""Assemble the r03 Mechanical Engineering builder from the Rossen local r5 base and the r03 parts.

    python audit/mechanical_engineering/second_pass/tools/assemble_r03.py [--rev rNN] [--no-current]

* parts dir: tools/<rev>_parts/ when it exists, else tools/r03_parts/; an optional <parts dir>/PARTS.txt (names
  separated by commas or whitespace) replaces the default part order below.
* --no-current: write only the revision builder, not the current-builder copy (static check while another
  revision's Blender job still has to exec the current builder).
* base: audit/mechanical_engineering/second_pass/rossen_local_2026-10-30/build_mechanical_engineering_second_pass_rossen_local_r5.py
  (CRLF -> LF); its docstring is replaced, and every top-level def/class/assignment that a part defines again is
  removed, together with build_rail (the RAIL block is not part of ME), main() and the trailing main()/save calls.
* parts (appended in this order): ext, int_core, int_bar, int_wings, int_gw, int_gw2, int_atrium, main.
* volumes.json is copied next to the builder's expected path (audit/mechanical_engineering/second_pass/).
* writes modular/buildings/build_mechanical_engineering_second_pass_r03.py and the current-builder copy
  modular/buildings/build_mechanical_engineering_second_pass.py, compiles both, and runs a symtable check for
  global names that are used inside functions but never defined.
"""
import ast
import builtins
import py_compile
import shutil
import symtable
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WC = HERE.parents[3]
SP = WC / "audit" / "mechanical_engineering" / "second_pass"
BASE = SP / "rossen_local_2026-10-30" / "build_mechanical_engineering_second_pass_rossen_local_r5.py"
PARTS = ["ext", "int_core", "int_bar", "int_wings", "int_gw", "int_gw2", "int_atrium", "main"]
REV = sys.argv[sys.argv.index("--rev") + 1] if "--rev" in sys.argv else "r03"
PDIR = HERE / f"{REV}_parts" if (HERE / f"{REV}_parts").is_dir() else HERE / "r03_parts"
if (PDIR / "PARTS.txt").exists():
    PARTS = (PDIR / "PARTS.txt").read_text(encoding="utf-8").replace(",", " ").split()
OUT = WC / "modular" / "buildings" / f"build_mechanical_engineering_second_pass_{REV}.py"
if "--out" in sys.argv:  # r04: assemble to a scratch path first, check it, then copy over the queued builder
    OUT = Path(sys.argv[sys.argv.index("--out") + 1]).resolve()
CUR = WC / "modular" / "buildings" / "build_mechanical_engineering_second_pass.py"
DROP_ALWAYS = {"build_rail", "main"}

DOC = '''"""Mechanical Engineering second-pass rebuild, revision REVTAG (rank 2, Rossen; exterior and interior).

Run headless on the saved library, which it edits in place and saves:
    blender -b modular/buildings/mechanical_engineering.blend --python modular/buildings/build_mechanical_engineering_second_pass.py

Assembled by audit/mechanical_engineering/second_pass/tools/assemble_r03.py from the Rossen local r5 builder
(audit/mechanical_engineering/second_pass/rossen_local_2026-10-30/, r5 asset sha256 3fdad4c3...) and the PTAG parts
in audit/mechanical_engineering/second_pass/tools/PTAG_parts/. Base asset for this run: the Tobin second-pass r02
library (sha256 e8439df6be091ad681ee535df571e692758734c0f6e50d8cfba9bda6ba569bc9), which still carries the
first-pass interior (first-pass asset sha256 06dd926b...).

What it does:
* keeps AssetRoot_mechanical_engineering, the collection, scene and local frame unchanged;
* moves the first-pass interior objects (estimated floor plates, slide-12 partitions) unchanged into the hidden
  child collection ME_FirstPass_Interior_Superseded_r03 (brief 1.5: never delete interiors), deletes every other
  object of the collection and rebuilds:
  - the exterior of the five connected wings (1932 bar, 1929 laboratory strip, 1942/1948 east wing, 2011 Gatewood
    mall wing, west wing, court block, atrium connector and east block) from volumes.json (Purdue GIS FID857 +
    2018 Indiana 3DEP LiDAR) and the r03 re-measured facade families; the detached RAIL block of r5 is dropped;
  - a full interior per wing (floor plates at the levels read from the sill/head lines, corridors, rooms, labs,
    classrooms, stairs, the Gatewood atrium with its balconies, columns, skylights and the Heavilon clock).
All heights, opening sizes and estimated rooms are labelled in research/second_pass/buildings/mechanical_engineering/
interior_layout.md and the dossier; nothing here is a survey value.
"""
'''


def defined_names(tree):
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    names.add(t.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def main():
    base = BASE.read_bytes().decode("utf-8").replace("\r\n", "\n")
    parts = {p: (PDIR / f"{p}.py").read_text(encoding="utf-8").replace("\r\n", "\n") for p in PARTS}
    redefined = set()
    seen = {}
    for p in PARTS:
        names = defined_names(ast.parse(parts[p], filename=f"{p}.py"))
        for n in names:
            seen.setdefault(n, []).append(p)
        redefined |= names
    dup = {n: ps for n, ps in sorted(seen.items()) if len(ps) > 1}
    if dup:
        print("assemble_r03: names defined in more than one part (the last one wins):", dup)
    tree = ast.parse(base)
    lines = base.split("\n")
    drop = []  # (start, end) 1-based inclusive
    for i, node in enumerate(tree.body):
        name = None
        if i == 0 and isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant):
            drop.append((node.lineno, node.end_lineno))
            continue
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            name = node.name
        elif isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
        elif isinstance(node, ast.Expr):  # trailing main() / save calls
            drop.append((node.lineno, node.end_lineno))
            continue
        if name and (name in redefined or name in DROP_ALWAYS):
            start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", [])])
            drop.append((start, node.end_lineno))
    keep = [True] * len(lines)
    for s, e in drop:
        for k in range(s - 1, e):
            keep[k] = False
    kept = "\n".join(l for l, k in zip(lines, keep) if k)
    while "\n\n\n\n" in kept:
        kept = kept.replace("\n\n\n\n", "\n\n\n")
    src = DOC.replace("REVTAG", REV).replace("PTAG", PDIR.name[:-6]) + kept.strip("\n") + "\n\n\n" + "\n\n".join(parts[p].strip("\n") + "\n" for p in PARTS)
    OUT.write_bytes(src.encode("utf-8"))
    if "--no-current" not in sys.argv and "--out" not in sys.argv:
        shutil.copyfile(OUT, CUR)
    vol_dst = SP / "volumes.json"
    vol_src = SP / "rossen_local_2026-10-30" / "volumes.json"
    if not vol_dst.exists() or vol_dst.read_bytes() != vol_src.read_bytes():
        shutil.copyfile(vol_src, vol_dst)
    py_compile.compile(str(OUT), doraise=True)
    # undefined-global check
    st = symtable.symtable(src, str(OUT), "exec")
    mod_defined = {s.get_name() for s in st.get_symbols() if s.is_assigned() or s.is_imported()}
    mod_defined |= set(dir(builtins)) | {"__file__", "__name__"}
    missing = {}

    def walk(t):
        for s in t.get_symbols():
            if (s.is_global() or (s.is_referenced() and not s.is_local() and not s.is_free())) and \
                    s.get_name() not in mod_defined:
                missing.setdefault(s.get_name(), set()).add(t.get_name())
        for c in t.get_children():
            walk(c)

    for c in st.get_children():
        walk(c)
    dropped_names = sorted(n for n in redefined if f"def {n}(" in base or f"\n{n} =" in base)
    print("assemble_r03: base lines", len(lines), "-> kept", kept.count("\n") + 1, "; output lines",
          src.count("\n") + 1)
    print("assemble_r03: r5 names replaced by parts:", len(dropped_names))
    print("assemble_r03: parts from", PDIR.name, PARTS)
    cur_note = "" if ("--no-current" in sys.argv or "--out" in sys.argv) else "and " + str(CUR.relative_to(WC))
    print("assemble_r03: wrote", OUT, cur_note)
    if missing:
        print("assemble_r03: UNDEFINED GLOBALS:", {k: sorted(v)[:4] for k, v in sorted(missing.items())})
        sys.exit(6)
    print("assemble_r03: compile OK, no undefined globals")


if __name__ == "__main__":
    main()
