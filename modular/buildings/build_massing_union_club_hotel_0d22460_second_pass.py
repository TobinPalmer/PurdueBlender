"""Union Club Hotel (massing_union_club_hotel_0d22460) second-pass exterior builder.

Run through the batch wrapper (Blender 5.2.3 LTS, background, factory startup):
  python audit/second_pass_rossen_next30/tools/run_blender.py --building massing_union_club_hotel_0d22460 -- \
      --python modular/buildings/build_massing_union_club_hotel_0d22460_second_pass.py -- --base <r00 .blend>

Opens the first-pass asset (verified by SHA-256), removes the old exterior meshes, rebuilds
the exterior from the second-pass parts (modular/buildings/second_pass/..._partA/B/C/D.py on
top of ..._lib.py and the shared scripts/second_pass/sp_kit.py), adds an identity AssetRoot,
turns the GIS footprint object into a thin slab, drops Blender's machine-specific
grease-pencil brush library link, and saves modular/buildings/massing_union_club_hotel_0d22460.blend.
Geometry is authored in research-local metres and moved into the asset's campus frame here.
"""
import hashlib
import importlib
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

BID = 'massing_union_club_hotel_0d22460'
BASE_SHA = '716e12ab4a93c0fb20659ef54577bd3fd5d25e1d380a6a35a6e27a78b975f313'
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
ASSET = os.path.join(REPO, 'modular', 'buildings', BID + '.blend')
OFF = Vector((235.802, -284.826, 0.0))       # research-local -> asset (campus) frame
FOOTPRINT = 'Union Club Hotel'

# GIS footprint ring in research-local metres (city GIS polygon, GIS_FID 663)
RING = [(4.55, 76.74), (4.55, 78.57), (0.04, 78.59), (0.0, 115.22), (6.55, 115.28), (6.59, 119.33),
        (32.19, 119.42), (32.22, 116.54), (34.89, 116.60), (34.94, 106.53), (32.50, 106.50), (32.46, 103.94),
        (15.28, 103.91), (15.38, 82.88), (24.03, 82.48), (23.98, 79.51), (27.27, 79.55), (27.34, 76.95),
        (30.48, 76.95), (30.64, 46.15), (30.66, 42.47), (30.67, 40.88), (21.44, 40.84), (21.28, 26.14),
        (29.83, 26.26), (29.73, 17.96), (40.71, 17.71), (40.71, 11.08), (30.02, 11.05), (29.98, 8.94),
        (20.24, 8.78), (20.24, 4.67), (22.98, 4.67), (22.98, 4.81), (25.24, 4.81), (25.24, 2.75),
        (25.10, 2.75), (25.11, 0.61), (4.71, 0.41), (4.71, 0.00), (4.50, 0.00), (3.54, 0.98),
        (3.53, 3.31), (4.50, 4.29), (4.71, 4.29), (4.70, 8.76), (5.21, 8.76), (5.24, 41.57),
        (8.88, 41.52), (8.83, 44.21), (14.29, 44.16), (14.13, 76.64), (7.59, 76.74)]


def args():
    """--base <r00 .blend> (required); --out <.blend> (optional, default: the asset path; used for
    test builds into the cache while a review of the committed asset is running)."""
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    base = None
    out = ASSET
    if '--base' in a:
        base = a[a.index('--base') + 1]
    if '--out' in a:
        out = a[a.index('--out') + 1]
    if not base:
        raise SystemExit('usage: ... -- --base <first-pass r00 .blend> [--out <.blend>]')
    return os.path.abspath(base), os.path.abspath(out)


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def ensure_in_view_layer(col):
    sc = bpy.context.scene
    if col.name in [c.name for c in sc.collection.children_recursive]:
        return False
    sc.collection.children.link(col)
    return True


def footprint_slab(A, ob):
    """Replace the first-pass footprint mesh with a 0.25 m slab under grade (keeps the object,
    its name, transform and custom properties, e.g. GIS_FID)."""
    inv = ob.matrix_world.inverted()
    bm = bmesh.new()
    pts = [Vector((x, y, 0.0)) + OFF for x, y in RING]
    bot = [bm.verts.new(inv @ Vector((p.x, p.y, -0.25))) for p in pts]
    top = [bm.verts.new(inv @ Vector((p.x, p.y, 0.0))) for p in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bm.faces.new(top)
    bm.faces.new(list(reversed(bot)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    old = ob.data
    me = bpy.data.meshes.new(FOOTPRINT + '_slab')
    bm.to_mesh(me)
    bm.free()
    me.materials.append(A.mat('stone'))
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    mw = ob.matrix_world.copy()
    ob.parent = A.root
    ob.matrix_parent_inverse = A.root.matrix_world.inverted()
    ob.matrix_world = mw


def drop_brush_links():
    """Blender 4.5 stores the active grease-pencil draw brush as a linked asset from the
    install's essentials_brushes-gp_draw.blend (machine-specific path). Remove it."""
    report = {}
    for lib in list(bpy.data.libraries):
        report.setdefault('libraries_removed', []).append(lib.filepath)
        bpy.data.libraries.remove(lib)
    for b in list(bpy.data.brushes):
        report.setdefault('brushes_removed', []).append(b.name)
        bpy.data.brushes.remove(b)
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    report['libraries_left'] = [l.filepath for l in bpy.data.libraries]
    report['brushes_left'] = [b.name for b in bpy.data.brushes]
    report.update(scrub_paths())
    return report


def _user_map(ids):
    # no fallback: an empty map would make every weak-referenced ID look unused and delete it
    return bpy.data.user_map(subset=ids)


def scrub_paths():
    """Remove machine-specific path strings that survive the library purge:
    - local IDs appended from the brush file keep a LibraryWeakReference with the old absolute
      path (r01: material 'Material'); unused ones are deleted, used ones are swapped for a
      plain copy;
    - file-browser 'last directory' strings in the stored UI (FileSelectParams)."""
    rep = {'weak_refs': [], 'file_dirs_cleared': 0}
    cols = ('materials', 'node_groups', 'images', 'textures', 'palettes', 'meshes', 'objects',
            'curves', 'grease_pencils', 'cameras', 'lights', 'worlds')
    found = []
    for attr in cols:
        for idb in list(getattr(bpy.data, attr, ())):
            wr = getattr(idb, 'library_weak_reference', None)
            if wr is not None and (wr.filepath or wr.id_name):
                found.append((attr, idb))
    umap = _user_map([idb for _, idb in found])
    for attr, idb in found:
        users = sorted(u.name for u in umap.get(idb, ()))
        entry = {'type': attr, 'name': idb.name, 'path': idb.library_weak_reference.filepath,
                 'users': users, 'fake_user': idb.use_fake_user}
        if not users or users == [idb.name]:
            getattr(bpy.data, attr).remove(idb)
            entry['action'] = 'removed (unused)'
        else:
            new = idb.copy()
            if getattr(new, 'library_weak_reference', None) is None or not new.library_weak_reference.filepath:
                idb.user_remap(new)
                nm = idb.name
                getattr(bpy.data, attr).remove(idb)
                new.name = nm
                entry['action'] = 'replaced by a plain copy'
            else:
                getattr(bpy.data, attr).remove(new)
                entry['action'] = 'kept (copy keeps the reference)'
        rep['weak_refs'].append(entry)
    for scr in bpy.data.screens:
        for area in scr.areas:
            for sp in area.spaces:
                if sp.type != 'FILE_BROWSER':
                    continue
                prm = getattr(sp, 'params', None)
                if prm is None:
                    continue
                try:
                    # r02: RNA writes only up to the new NUL, so b'' alone left the old path bytes
                    # in the fixed-size buffer (found by the r01 needle scan); overwrite first
                    prm.directory = b'x' * 255
                    prm.directory = b''
                    rep['file_dirs_cleared'] += 1
                except TypeError as e:                       # recorded and printed, never silent
                    rep.setdefault('file_dir_errors', []).append(repr(e))
    return rep


def hygiene(asset_col):
    """r01 review (file hygiene): drop the factory-startup 'Collection' (Cube, Light, Camera) that
    the base file carried, then any data blocks left without users (e.g. the orphan 'Material')."""
    rep = {'objects': [], 'collections': [], 'data': []}
    keep = {o.name for o in asset_col.all_objects}
    for c in list(bpy.data.collections):
        if c == asset_col or c.name.split('.')[0] != 'Collection':
            continue
        for o in list(c.objects):
            if o.name not in keep and o.name.split('.')[0] in ('Cube', 'Light', 'Camera'):
                rep['objects'].append(o.name)
                bpy.data.objects.remove(o, do_unlink=True)
        if len(c.all_objects) == 0 and len(c.children) == 0:
            rep['collections'].append(c.name)
            bpy.data.collections.remove(c)
    for blk in (bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for d in list(blk):
            if d.users == 0:
                rep['data'].append(d.name)
                blk.remove(d)
    return rep


def main():
    base, out = args()
    got = sha256(base)
    if got != BASE_SHA:
        raise SystemExit(f'base SHA mismatch: {got}')
    sys.path.insert(0, os.path.join(REPO, 'modular', 'buildings', 'second_pass'))
    L = importlib.import_module('build_massing_union_club_hotel_0d22460_lib')
    PA = importlib.import_module('build_massing_union_club_hotel_0d22460_partA')
    PB = importlib.import_module('build_massing_union_club_hotel_0d22460_partB')
    PC = importlib.import_module('build_massing_union_club_hotel_0d22460_partC')
    PD = importlib.import_module('build_massing_union_club_hotel_0d22460_partD')

    A = L.K.Asset(base, BID, keep_regex='^' + FOOTPRINT + '$', prefix='UCH')
    A.path = out
    linked_tmp = ensure_in_view_layer(A.col)
    if A.root is None:
        root = bpy.data.objects.new('AssetRoot', None)
        root.empty_display_type = 'PLAIN_AXES'
        A.col.objects.link(root)
        A.root = root
    A.root.matrix_world = Matrix.Identity(4)
    keep = {A.root.name, FOOTPRINT}

    L.setup_materials(A)
    PA.build(A, L)
    PB.build(A, L)
    PC.build(A, L)
    PD.build(A, L, L.K)

    T = Matrix.Translation(OFF)
    for ob in A.col.all_objects:
        if ob.name in keep or ob.type != 'MESH':
            continue
        ob.data.transform(T)
        if ob.parent is None:
            ob.parent = A.root
    fp = A.col.all_objects.get(FOOTPRINT)
    if fp is None:
        raise SystemExit('footprint object missing')   # r02: fail closed (footprint gate)
    footprint_slab(A, fp)

    rep = drop_brush_links()
    print('BRUSH/LIBRARY CLEANUP', rep)
    print('HYGIENE', hygiene(A.col))
    if linked_tmp:
        bpy.context.scene.collection.children.unlink(A.col)

    lo = Vector((1e9, 1e9, 1e9))
    hi = -lo
    nmesh = 0
    for ob in A.col.all_objects:
        if ob.type != 'MESH':
            continue
        nmesh += 1
        for v in ob.data.vertices:          # (ob.bound_box can be stale after data.transform)
            w = ob.matrix_world @ v.co
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    print(f'OBJECTS {len(A.col.all_objects)} meshes {nmesh}')
    print(f'BOUNDS x {lo.x:.3f}..{hi.x:.3f} y {lo.y:.3f}..{hi.y:.3f} z {lo.z:.3f}..{hi.z:.3f}')
    # r03: fail closed before saving. r02 saved an EMPTY UCH_CantedBay_Walls (0 verts) whose origin
    # stretched the fresh-open world bounds to (0, 0) and mis-framed every view (tools/canted_probe.py).
    empty = sorted(ob.name for ob in A.col.all_objects if ob.type == 'MESH' and len(ob.data.vertices) == 0)
    if empty:
        raise SystemExit(f'empty meshes (0 vertices): {empty}')
    if not (235.0 <= lo.x and hi.x <= 280.0 and -286.0 <= lo.y and hi.y <= -160.0
            and -0.5 <= lo.z and hi.z <= 25.0):
        raise SystemExit('mesh bounds outside the expected box x 235..280, y -286..-160, z -0.5..25')
    nm = {}
    for ob in A.col.all_objects:
        if ob.type == 'MESH' and ob.name.endswith('_Walls'):
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            k = sum(1 for e in bm.edges if not e.is_manifold)
            bm.free()
            if k:
                nm[ob.name] = k
    print('NONMANIFOLD_WALLS', sorted(nm.items()))
    A.save()
    print('SAVED', A.path)


main()
