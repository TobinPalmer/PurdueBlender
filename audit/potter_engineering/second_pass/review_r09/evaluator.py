import bpy, hashlib, json, sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

out = Path(__file__).resolve().parent
base, candidate = (
    Path(path).resolve() for path in sys.argv[sys.argv.index("--") + 1 :]
)
expected = [
    "2f19190a875c66f17428fd86e51e61000cb45ace7d2c7a637852e0e54aa2b70a",
    "25497dfc6de2b674fdf25adffb8809514e4a397fd01dc9fdf2dfaaab30d0b608",
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signature(o):
    d = {
        "type": o.type,
        "matrix": [[round(v, 6) for v in row] for row in o.matrix_world],
        "materials": [m.name if m else None for m in o.data.materials]
        if o.type == "MESH"
        else [],
    }
    if o.type == "MESH":
        d.update(
            vertices=[tuple(round(x, 6) for x in v.co) for v in o.data.vertices],
            polygons=[list(q.vertices) for q in o.data.polygons],
        )
    return hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()


def snapshot(path):
    bpy.ops.wm.open_mainfile(filepath=str(path))
    c = bpy.data.collections["Asset_potter_engineering"]
    objects = list(c.all_objects)
    return {
        "sha256": digest(path),
        "version": bpy.app.version_string,
        "count": len(objects),
        "signatures": {o.name: signature(o) for o in objects},
        "libraries": [x.filepath for x in bpy.data.libraries],
        "external_images": [
            x.filepath
            for x in bpy.data.images
            if x.source == "FILE" and x.filepath and not x.packed_file
        ],
        "roots": {
            o.name: [list(row) for row in o.matrix_world]
            for o in c.objects
            if o.type == "EMPTY"
        },
    }


a = snapshot(base)
b = snapshot(candidate)
assert [a["sha256"], b["sha256"]] == expected and bpy.app.version[:2] == (5, 3)
changed = [
    n
    for n in sorted(set(a["signatures"]) | set(b["signatures"]))
    if a["signatures"].get(n) != b["signatures"].get(n)
]
c = bpy.data.collections["Asset_potter_engineering"]
dg = bpy.context.evaluated_depsgraph_get()


def geom(o):
    e = o.evaluated_get(dg)
    m = e.to_mesh()
    v = [e.matrix_world @ x.co for x in m.vertices]
    f = [list(x.vertices) for x in m.polygons]
    e.to_mesh_clear()
    return v, f


def bbox(v):
    return [[min(x[i] for x in v), max(x[i] for x in v)] for i in range(3)]


def overlap(a, b):
    return all(x[0] <= y[1] and y[0] <= x[1] for x, y in zip(a, b))


obj = bpy.data.objects["POTR_r08_254_cross_pipe"]
v, f = geom(obj)
bb = bbox(v)
tree = BVHTree.FromPolygons(v, f)
axis = max(range(3), key=lambda i: bb[i][1] - bb[i][0])
endpoints = []
for value in bb[axis]:
    ring = [p for p in v if abs(p[axis] - value) < 1e-4]
    endpoints.append(sum(ring, Vector()) / len(ring))
hits = []
distances = [[], []]
named = {}
for o in c.all_objects:
    if o == obj or o.type != "MESH":
        continue
    ov, of = geom(o)
    if not ov or not of:
        continue
    ob = bbox(ov)
    ot = BVHTree.FromPolygons(ov, of)
    if overlap(bb, ob):
        h = tree.overlap(ot)
        if h:
            hits.append({"object": o.name, "surface_pairs": len(h)})
    for i, p in enumerate(endpoints):
        near = ot.find_nearest(p)
        if near:
            distances[i].append({"object": o.name, "distance_m": round(near[3], 5)})
    if o.name in (
        "POTR_r08_254_dark_main",
        "POTR_r08_254_pale_main",
        "POTR_r08_254_conduit",
    ):
        named[o.name] = {
            "bounds": ob,
            "z_gap_m": max(ob[2][0] - bb[2][1], bb[2][0] - ob[2][1], 0),
        }
report = {
    "baseline": a,
    "candidate": b,
    "changed_signatures": changed,
    "cross_bounds": bb,
    "cross_axis": axis,
    "endpoints": [list(p) for p in endpoints],
    "endpoint_nearest_surfaces": [
        sorted(x, key=lambda t: t["distance_m"])[:8] for x in distances
    ],
    "cross_surface_intersections": hits,
    "named_service_aabb": named,
    "method": "Evaluated world-space meshes; BVH surface overlap and endpoint-center nearest mesh surface. Surface tests do not detect complete containment; endpoint distances are not proof of connections; AABB gaps establish pair separation only.",
}
(out / "geometry.json").write_text(json.dumps(report, indent=2))
# Render the exact freshly opened candidate, with inherited approximate review cameras.
sys.path.insert(0, str(out.parent / "tools"))
import render_details as r

sc = r.setup(16)
r.camera(sc, (37.6, 30.6, 6.50), target=(33.0, 28.0, 7.60), lens=16)
sc.render.resolution_x = 900
sc.render.resolution_y = 582
sc.render.resolution_percentage = 100
sc.view_settings.exposure = 1.5
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = str(out / "r09_254.png")
bpy.ops.render.render(write_still=True)
r.add_ground(sc)
r.camera(sc, (63.2, -12.4, 1.75), target=(53.7, -1.0, 4.3), lens=23)
sc.view_settings.exposure = 0
sc.render.filepath = str(out / "r09_se.png")
bpy.ops.render.render(write_still=True)
print(
    "AUDIT CHANGED",
    changed,
    "HITS",
    hits,
    "ENDPOINTS",
    report["endpoint_nearest_surfaces"],
)
from decimal import Decimal

ext = {
    "windows_and_openings": ("3.00", "2.92"),
    "signature_architecture": ("2.50", "2.36"),
    "proportions_and_roof": ("2.00", "1.91"),
    "materials_and_depth": ("1.50", "1.38"),
    "consistency": ("1.00", "0.94"),
}
inter = {
    "levels_and_slabs": ("3.00", "2.97"),
    "layout": ("3.00", "2.87"),
    "signature_spaces": ("2.00", "1.82"),
    "materials_ceilings_lighting": ("2.00", "1.84"),
}


def scores(d):
    return {k: {"max": float(x), "awarded": float(y)} for k, (x, y) in d.items()}


result = {
    "building_id": "potter_engineering",
    "revision": "r09",
    "asset_sha256": b["sha256"],
    "baseline_sha256": a["sha256"],
    "blender_version": b["version"],
    "score": float(sum(Decimal(v[1]) for v in ext.values())),
    "interior_score": float(sum(Decimal(v[1]) for v in inter.values())),
    "criteria": scores(ext),
    "interior_criteria": scores(inter),
    "gates": {
        "exact_identity_and_reopen": True,
        "expected_collection_and_identity_root": len(b["roots"]) == 1
        and list(b["roots"].values())[0]
        == [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
        "no_linked_libraries_or_unpacked_file_images": not b["libraries"]
        and not b["external_images"],
        "raw_object_signatures_only_cross_pipe_changed": changed
        == ["POTR_r08_254_cross_pipe"],
        "cross_vs_named_mains_and_conduit_separated": all(
            x["z_gap_m"] > 0 for x in named.values()
        ),
        "cross_surface_intersections_detected": bool(hits),
        "complete_interior_clearance_and_endpoints": False,
        "reference_coverage": False,
        "exterior_discrepancy_resolved": False,
        "all_applicable_criteria_pass": False,
        "master_integration": "not assessed",
    },
    "accepted": False,
    "acceptance_threshold": 10.0,
    "limitations": [
        "Raw signatures do not establish shader, modifier, visibility, lighting or scene equivalence.",
        "Surface overlap cannot rule out containment; endpoint-center distances do not establish physical connections; remaining service pairs not comprehensively checked.",
        "Photographic cameras approximate; ground plane assumed; study image does not establish pipe route or materials.",
        "Basement and mezzanine excluded per prior scope; campus placement and integration not assessed.",
    ],
    "evidence": [
        "geometry.json",
        "r09_254.png",
        "r09_se.png",
        "../review_r08/candidate_254.png",
        "../review_r08/candidate_se.png",
        "../review_r08/labs.jpg",
        "../review_r08/source.jpg",
        "../review_r08/review.md",
        "review.md",
    ],
    "notes": "Criterion scores carry forward bounded r08 judgments: crossing repaired but unresolved endpoints, routing and room 256 retain signature-space deduction.",
}
result["asset_path"] = "modular/buildings/potter_engineering.blend"
result["exterior_score"] = result["score"]
(out / "result.json").write_text(json.dumps(result, indent=2) + "\n")
