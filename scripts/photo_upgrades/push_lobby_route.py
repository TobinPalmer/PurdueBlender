"""Run in Blender with the PUSH file open and -- OUTPUT.json.

Probe the model only. The three sampled lines do not certify clearance,
accessibility, runtime collisions or the as-built location of the lab.
"""

import hashlib
import json
import math
import sys
from itertools import pairwise
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

origin = Vector((-205.407503363, 330.613891019, 0))
rot = Matrix.Rotation(math.radians(-50.6569950969), 3, "Z")
scene = bpy.context.scene
deps = bpy.context.evaluated_depsgraph_get()


def probe(x, y):
    hit, p, _n, _j, _o, _ = scene.ray_cast(
        deps, origin + rot @ Vector((x, y, 3.40)), Vector((0, 0, -1)), distance=3.1
    )
    if not hit:
        return None
    return round(p.z, 4)


report = {
    "sha256": hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    "origin": list(origin),
    "rotation_degrees": -50.6569950969,
    "method": "Vertical rays down from 3.40 m at <= 10 mm spacing. Three lines per segment. Flag misses, unexpected surface heights and adjacent changes above 185 mm.",
    "routes": {},
}
for name, x in [("steps", 20.6), ("slope", 24.75)]:
    points = [
        (26.65, 10.19),  # Stand clear of the waiting table at the camera edge.
        (27.52, 10.19),
        (27.52, 8.62),
        (x, 8.62),
        (x, 5.45),
        (28.73, 5.45),
        (28.73, 3.6),
    ]
    lines = []
    for a, b in pairwise(points):
        delta = Vector(b) - Vector(a)
        across = Vector((-delta.y, delta.x)).normalized()
        count = math.ceil(delta.length * 100)
        for offset in [-0.20, 0, 0.20]:
            failures = []
            samples = []
            last = None
            for k in range(count + 1):
                u, v = Vector(a) + delta * (k / count) + across * offset
                z = probe(u, v)
                if (
                    z is None
                    or z < 0.555
                    or z > 1.425
                    or (v > 8.31 and abs(z - 0.56) > 0.01)
                    or (v < 6.28 and abs(z - 1.40) > 0.025)
                    or (last is not None and abs(z - last) > 0.185)
                ):
                    failures.append((round(u, 4), round(v, 4), z))
                if z is not None:
                    samples.append(z)
                last = z
            lines.append(
                {
                    "start": a,
                    "end": b,
                    "offset": offset,
                    "count": count + 1,
                    "misses": sum(z is None for _, _, z in failures),
                    "flagged": len(failures),
                    "examples": failures[:4],
                    "min_z": min(samples),
                    "max_z": max(samples),
                }
            )
            if failures:
                print(name, a, b, offset, len(failures), failures[:2])
    report["routes"][name] = lines
report["samples"] = sum(
    l["count"] for lines in report["routes"].values() for l in lines
)
report["flags"] = sum(
    l["flagged"] for lines in report["routes"].values() for l in lines
)
# The finish tile masks the underlying seam, so test the core separately.
core = bpy.data.objects["PUSH_Interior_Core"]
inv = core.matrix_world.inverted()
seams = {}
for name, points in {
    "lab": [(28.4, y) for y in (4.0, 4.5, 5, 5.5, 6)],
    "landing": [(x, 6.295) for x in (18.8, 20.6, 22.4, 23.5, 24.75, 26)],
}.items():
    seams[name] = []
    for x, y in points:
        hit, pt, _, _ = core.ray_cast(
            inv @ (origin + rot @ Vector((x, y, 1.8))),
            Vector((0, 0, -1)),
            distance=0.55,
        )
        seams[name].append(
            [x, y, round((core.matrix_world @ pt).z, 4) if hit else None]
        )
report["core_seams"] = seams
print(seams)
print(report["samples"], report["flags"])
Path(sys.argv[-1]).write_text(json.dumps(report, indent=2) + "\n")
