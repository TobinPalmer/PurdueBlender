# ======================================================================== r03 main
SUPERSEDED = "ME_FirstPass_Interior_Superseded_r03"
FIRST_PASS_INTERIOR = ("ME_Official_857_Estimated_Floor", "ME_Official_108_Estimated_Floor", "ME_Slide12_Partition")
from mathutils import Matrix
BAKED = []


def world_of(o):
    """World matrix from the stored transform chain. matrix_world is not evaluated for hidden objects, so after a
    reload it reads back as identity; never trust it for the kept (hidden) first-pass objects."""
    if o.parent is None:
        return o.matrix_basis.copy()
    return world_of(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis


def world_points(ob, W):
    if ob.type == "MESH":
        return [W @ v.co for v in ob.data.vertices]
    return [W.translation.copy()]


def keep_first_pass_interior(coll, root):
    """Brief 1.5: never delete the first-pass interior. Its estimated floor plates and slide-12 partitions are
    superseded by the r03 interior, so they move (unchanged in world space) into a hidden child collection of
    Asset_mechanical_engineering instead of being deleted. Their parent becomes AssetRoot (identity) with the world
    matrix preserved: in the base asset some were parented to first-pass shell objects that are deleted below,
    which would otherwise shift them."""
    sub = bpy.data.collections.get(SUPERSEDED)
    if sub is None:
        sub = bpy.data.collections.new(SUPERSEDED)
    if sub.name not in [c.name for c in coll.children]:
        coll.children.link(sub)
    moved = []
    before = {}
    rw_inv = world_of(root).inverted()
    for ob in list(coll.all_objects):
        if ob.name.startswith(FIRST_PASS_INTERIOR):
            W = world_of(ob)
            before[ob.name] = world_points(ob, W)
            if ob.parent is not None and ob.parent != root:
                print(PFX + "REPARENT", ob.name, "from", ob.parent.name)
            L = rw_inv @ W
            ob.parent = root
            ob.matrix_parent_inverse = Matrix.Identity(4)
            if ob.type == "MESH":
                # bake the transform into the mesh data: a hidden object's matrix_world reloads as identity, and
                # with baked data identity is its true placement under AssetRoot (identity at the asset origin)
                if ob.data.users > 1:
                    ob.data = ob.data.copy()
                ob.data.transform(L)
                ob.data.update()
                ob.matrix_basis = Matrix.Identity(4)
                BAKED.append(ob.name)
            else:
                ob.matrix_basis = L
            for c in list(ob.users_collection):
                if c != sub:
                    c.objects.unlink(ob)
            if sub not in ob.users_collection:
                sub.objects.link(ob)
            ob.hide_render = True
            ob.hide_viewport = True
            moved.append(ob.name)
    sub.hide_render = True
    sub.hide_viewport = True
    def walk(lc):
        if lc.collection == sub:
            lc.hide_viewport = True
        for ch in lc.children:
            walk(ch)

    for sc in bpy.data.scenes:
        for vl in sc.view_layers:
            walk(vl.layer_collection)
    return sub, moved, before


def main():
    coll = bpy.data.collections[COLL]
    root = bpy.data.objects[ROOT]
    sub, moved, before = keep_first_pass_interior(coll, root)
    print(PFX + "KEPT_FIRST_PASS_INTERIOR", len(moved), sorted(moved)[:3], "...")
    removed = {}
    for ob in list(coll.all_objects):
        if ob.name == ROOT or sub in ob.users_collection:
            continue
        key = "_".join(ob.name.split("_")[:3])
        removed[key] = removed.get(key, 0) + 1
        bpy.data.objects.remove(ob, do_unlink=True)
    print(PFX + "REMOVED", sum(removed.values()), sorted(removed.items()))
    bpy.context.view_layer.update()
    # Placement check from the stored transform chain (not matrix_world, stale for hidden objects): every kept
    # first-pass vertex must stay where it was. audit/complete_me/partitions.py built the slide-12 partitions at
    # world z 0..3.8, which the chain reproduces (r03 build 1 misread them at z -1.9..1.9 via matrix_world).
    vmax = 0.0
    for n in moved:
        ob = bpy.data.objects[n]
        for a, b in zip(before[n], world_points(ob, world_of(ob))):
            vmax = max(vmax, (a - b).length)
    print(PFX + "FIRST_PASS_MAX_VERTEX_DELTA", round(vmax, 6), "baked", len(BAKED))
    # Safety net (brief 1.5, below grade): nothing in the asset may lie below z=0, hidden or not.
    restored = []
    for n in moved:
        ob = bpy.data.objects[n]
        if ob.type != "MESH" or len(ob.data.vertices) == 0:
            continue
        zmin = min(p.z for p in world_points(ob, world_of(ob)))
        if zmin < -1e-4:
            ob.data.transform(Matrix.Translation((0.0, 0.0, -zmin)))
            ob.data.update()
            restored.append((n, round(-zmin, 4)))
    bpy.context.view_layer.update()
    print(PFX + "FIRST_PASS_Z_RESTORED", len(restored), sorted(set(s for _, s in restored)), restored[:3])
    for ch in list(coll.children):
        if ch != sub and len(ch.all_objects) == 0:
            bpy.data.collections.remove(ch)
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for cu in list(bpy.data.curves):
        if cu.users == 0:
            bpy.data.curves.remove(cu)
    for mat in list(bpy.data.materials):
        if mat.users == 0:
            bpy.data.materials.remove(mat)
    for img in list(bpy.data.images):
        if img.users == 0:
            bpy.data.images.remove(img)
        elif img.packed_file and os.path.isabs(img.filepath_raw):
            img.filepath_raw = "//" + bpy.path.basename(img.filepath_raw)
    for lib in list(bpy.data.libraries):
        print(PFX + "LIBRARY_PRESENT", lib.filepath)
    M = mats()
    VOLUMES.clear()
    VOLUMES.extend([("w1932", VOL["w1932"], 16.2), ("w1929", VOL["w1929"], 13.0), ("w1942", VOL["w1942"], 8.4),
                    ("g1", VOL["g1_mall"], 16.0), ("g2", VOL["g2_west"], 15.8), ("g3", VOL["g3_court"], 20.0)] +
                   [("gw_low", p, 13.3) for p in VOL["gw_low"]] + [("gw_east", p, 19.2) for p in VOL["gw_east"]] +
                   [("side_entry", VOL["side_entry"], 4.6)])
    TEXTS.clear()
    mb = MB()
    build_1932(mb)
    mb.build(PFX + "1932_North_Wing", M, root)
    build_1929(mb)
    mb.build(PFX + "1929_Central_Lab", M, root)
    build_1942(mb)
    mb.build(PFX + "1942_1948_East_Wing", M, root)
    build_gatewood(mb)
    mb.build(PFX + "Gatewood", M, root)
    n_int = build_interior(M, root)   # before the FONT loop: the atrium clock appends its numerals to TEXTS
    # engraved name over the historic doors (M01: two lines, MECHANICAL / ENGINEERING)
    A, B = Vector(uv(69.73, 0)), Vector(uv(0, 0))
    t = (B - A).normalized()
    out = Vector((t.y, -t.x))
    C = A + t * (69.73 - 54.07) - out * 0.45 + out * 0.026
    hdg = math.atan2(t.y, t.x)
    texts = [("Entrance_Name_0", "MECHANICAL", 0.22, (C.x, C.y, 5.0), hdg, "letter"),
             ("Entrance_Name_1", "ENGINEERING", 0.22, (C.x, C.y, 4.7), hdg, "letter")] + list(TEXTS)
    for (nm, body, size, loc, h, mk) in texts:
        cu = bpy.data.curves.new(PFX + nm, "FONT")
        cu.body = body
        cu.size = size
        cu.align_x = "CENTER"
        cu.extrude = 0.01 if size > 0.1 else 0.004
        ob = bpy.data.objects.new(PFX + nm, cu)
        coll.objects.link(ob)
        ob.parent = root
        ob.location = loc
        ob.rotation_euler = (math.pi / 2, 0, h)
        ob.data.materials.append(M.get(mk) or M["letter"])
    n_mesh = sum(1 for o in coll.all_objects if o.type == "MESH")
    print(PFX + "DONE", len(coll.all_objects), "objects", n_mesh, "meshes", n_int, "interior objects,",
          len(sub.objects), "superseded first-pass interior objects kept hidden")


main()
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath, compress=True)
