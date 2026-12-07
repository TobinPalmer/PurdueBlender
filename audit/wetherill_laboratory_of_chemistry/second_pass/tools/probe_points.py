"""Wetherill: ray probe (never saves). Prints what a downward ray hits at given building-frame points.

  ... run_blender.py --building wetherill_laboratory_of_chemistry -- <asset> --python tools/probe_points.py [--python ...]
Points are set in PTS below (building frame; asset local = BF turned 0.38 deg CCW). Up to 6 successive hits per ray.
"""
import bpy, math
from mathutils import Vector

THETA = math.radians(0.38)
PTS = [(20.5, -9.0, 4.04), (19.0, -10.2, 4.04), (22.3, -7.6, 4.04), (18.5, -7.3, 4.04), (16.0, -13.0, 4.04)]


def L(x, y, z):
    c, s = math.cos(THETA), math.sin(THETA)
    return Vector((x * c - y * s, x * s + y * c, z))


def main():
    deps = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene
    down = Vector((0.0, 0.0, -1.0))
    for (x, y, z) in PTS:
        o = L(x, y, z)
        for k in range(6):
            hit, loc, nor, idx, ob, _ = sc.ray_cast(deps, o, down, distance=30.0)
            if not hit:
                print('PROBE', (x, y), k, 'no hit')
                break
            mname = '?'
            try:
                me = ob.evaluated_get(deps).data
                mi = me.polygons[idx].material_index
                mname = me.materials[mi].name if me.materials[mi] else 'None'
            except Exception as e:
                mname = 'err %s' % e
            print('PROBE', (x, y), k, ob.name, 'z=%.3f' % loc.z, mname, 'n=(%.2f,%.2f,%.2f)' % tuple(nor),
                  'hidden' if ob.hide_render else '', flush=True)
            o = loc + down * 0.002
    for ob in bpy.data.objects:
        if ob.type != 'MESH':
            continue
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
        xs, ys, zs = [p.x for p in bb], [p.y for p in bb], [p.z for p in bb]
        if min(xs) < 23.0 and max(xs) > 18.0 and min(ys) < -7.0 and max(ys) > -11.0 and min(zs) < 4.05 and max(zs) > 3.4:
            print('OVERLAP', ob.name, 'z %.2f..%.2f' % (min(zs), max(zs)), 'x %.1f..%.1f y %.1f..%.1f' % (min(xs), max(xs), min(ys), max(ys)),
                  [m.name for m in ob.data.materials][:8])


main()
