"""Assemble, build, reopen and record one Mechanical Engineering revision (one shell call).

    python audit/mechanical_engineering/second_pass/tools/build_rev.py --rev r03 [--skip-build]

1. assemble_r03.py --rev <rev>   (parts -> modular/buildings/build_mechanical_engineering_second_pass[_<rev>].py)
2. run_blender.py: build on the official asset (the builder saves it, compressed)
3. run_blender.py: fresh_open_check.py on the saved asset -> audit/.../second_pass/<rev>/fresh_open_<rev>.json
4. SHA-256, size, bounds checks; exact copy to cache/mechanical_engineering/assets/<rev>_<sha12>.blend
5. audit/.../second_pass/<rev>/build_record.json
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WC = HERE.parents[3]
BID = "mechanical_engineering"
SP = WC / "audit" / BID / "second_pass"
ASSET = WC / "modular" / "buildings" / f"{BID}.blend"
CACHE = WC.parent / "cache" / BID / "assets"
RB = [sys.executable, str(WC / "audit" / "second_pass_rossen_next30" / "tools" / "run_blender.py"), "--building", BID]
MANIFEST_BOUNDS = [[-54.33, 62.83], [-34.06, 58.03], [0.0, 18.75]]


def run(cmd, label):
    print(f"== {label}", flush=True)
    r = subprocess.run(cmd, cwd=str(WC))
    if r.returncode != 0:
        print(f"== {label} FAILED exit {r.returncode}", flush=True)
        sys.exit(r.returncode)


def main():
    rev = sys.argv[sys.argv.index("--rev") + 1]
    out = SP / rev
    out.mkdir(parents=True, exist_ok=True)
    if "--base" in sys.argv:  # restore the base library byte-for-byte before building
        bsha = sys.argv[sys.argv.index("--base") + 1]
        cands = [WC / ".git" / "lfs" / "objects" / bsha[:2] / bsha[2:4] / bsha] + sorted(CACHE.glob(f"*{bsha[:12]}*.blend"))
        src = next((c for c in cands if c.exists()), None)
        if src is None or hashlib.sha256(src.read_bytes()).hexdigest() != bsha:
            print("== base asset not found or sha mismatch", bsha)
            sys.exit(7)
        shutil.copyfile(src, ASSET)
        print("== restored base", bsha[:12], "from", src)
    run([sys.executable, str(HERE / "assemble_r03.py"), "--rev", rev], "assemble")
    builder = WC / "modular" / "buildings" / f"build_{BID}_second_pass.py"
    fo = out / f"fresh_open_{rev}.json"
    dg = out / f"diag_bounds_{rev}.json"
    # --job <rev_job options>: build, reopen check and renders in ONE run_blender slot (the queue is long)
    job = sys.argv[sys.argv.index("--job") + 1:] if "--job" in sys.argv else None
    if job is not None:
        build = "--skip-build" not in sys.argv[:sys.argv.index("--job")]
        if "--base-sp" in job:
            sys.path.insert(0, str(HERE))
            import render_rev
            render_rev.base_asset()  # sha-verified cache copy of the base for the before renders
        jargs = ["--rev", rev] + (["--build"] if build else []) + job
        run(RB + ["--timeout", "14400", "--", str(ASSET), "--python", str(HERE / "rev_job.py"), "--"] + jargs,
            "rev_job " + " ".join(jargs))
        method = ("reopened from disk with bpy.ops.wm.open_mainfile after the builder's save, same Blender process "
                  "(rev_job.py)") if build else "opened at start-up of a new Blender process (rev_job.py)"
        views = []
    else:
        if "--skip-build" not in sys.argv:
            run(RB + ["--timeout", "1800", "--", str(ASSET), "--python", str(builder)], "build")
        views = sys.argv[sys.argv.index("--views") + 1:] if "--views" in sys.argv else []
        run(RB + ["--timeout", "2700" if views else "900", "--", str(ASSET), "--python", str(HERE / "post_check.py"),
                  "--", str(fo), str(dg)] + (["--views"] + views if views else []),
            "fresh_open_check + diag_bounds" + (" + me_views" if views else ""))
        method = "opened at start-up of a new Blender process (post_check.py)"
    if views:  # contact sheets of the test renders (interior / glazing / cutaways)
        vd = Path(views[0])
        sys.path.insert(0, str(HERE))
        import sheets
        for tag in ("int_", "glz_", "cut_"):
            imgs = sorted(str(p) for p in vd.glob(tag + "*.png"))
            if imgs:
                sheets.contact(str(vd / f"contact_{tag[:-1]}.jpg"), 2400, 3 if tag != "cut_" else 2, imgs)
    data = ASSET.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    res = json.loads(fo.read_text())
    wb = res["world_bounds"]
    checks = {
        "sha_matches_fresh_open": res["asset_sha256"] == sha,
        "z_min_ge_0": wb[2][0] >= -1e-4,
        "xy_within_manifest_bounds": all(wb[i][0] >= MANIFEST_BOUNDS[i][0] - 0.02 and
                                         wb[i][1] <= MANIFEST_BOUNDS[i][1] + 0.02 for i in range(2)),
        "size_under_25MB": len(data) < 25 * 1024 * 1024,
        "no_linked_libraries": not res["linked_libraries"],
        "no_external_images": not res["external_images"],
        "all_meshes_have_material": not res["objects_without_material"],
        "root_identity": res["root_is_identity"], "collection_present": res["collection_present"],
        "scene_present": res["scene_present"],
        "no_geometry_below_ground": not any("zmin" in o["out"] for o in json.loads(dg.read_text())["objects"]),
    }
    CACHE.mkdir(parents=True, exist_ok=True)
    cp = CACHE / f"{rev}_{sha[:12]}.blend"
    shutil.copyfile(ASSET, cp)
    rec = {"revision": rev, "asset": f"modular/buildings/{BID}.blend", "asset_sha256": sha, "size_bytes": len(data),
           "object_count": res["object_count"], "mesh_count": res["mesh_count"], "world_bounds": wb,
           "manifest_local_bounds": MANIFEST_BOUNDS, "checks": checks,
           "builder": f"modular/buildings/build_{BID}_second_pass_{rev}.py", "cache_copy": str(cp),
           "fresh_open": str(fo.relative_to(WC)).replace("\\", "/"), "fresh_open_method": method}
    (out / "build_record.json").write_text(json.dumps(rec, indent=1))
    print(json.dumps({k: rec[k] for k in ("asset_sha256", "size_bytes", "object_count", "mesh_count",
                                            "world_bounds", "checks")}, indent=1))
    if job is not None and ("--sp" in job or "--views" in job):  # sheets, comparisons, render_meta.json
        pre = sys.argv[:sys.argv.index("--job")]
        fw = []
        if "--views" in job:
            i = job.index("--views")
            fw += ["--scale", job[i + 1], "--samples", job[i + 2]]
        for k in ("--before-test", "--after-test", "--before-label"):
            if k in pre:
                fw += [k, pre[pre.index(k) + 1]]
        run([sys.executable, str(HERE / "render_rev.py"), "--rev", rev, "--steps", "sheets"] + fw, "sheets")


if __name__ == "__main__":
    main()
