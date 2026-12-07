# ======================================================================== r03 main
SUPERSEDED = "ME_FirstPass_Interior_Superseded_r03"
FIRST_PASS_INTERIOR = ("ME_Official_857_Estimated_Floor", "ME_Official_108_Estimated_Floor", "ME_Slide12_Partition")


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
    for ob in list(coll.all_objects):
        if ob.name.startswith(FIRST_PASS_INTERIOR):
            mw = ob.matrix_world.copy()
            before[ob.name] = mw.copy()
            if ob.parent is not None and ob.parent != root:
                print(PFX + "REPARENT", ob.name, "from", ob.parent.name)
            ob.parent = root
            ob.matrix_parent_inverse.identity()
            ob.matrix_world = mw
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
    dmax = max((max(abs(a - b) for ra, rb in zip(before[n], bpy.data.objects[n].matrix_world) for a, b in zip(ra, rb))
                for n in moved), default=0.0)
    print(PFX + "FIRST_PASS_MAX_MATRIX_DELTA", round(dmax, 6))
    # The first pass (audit/complete_me/partitions.py) built the slide-12 partitions at world z 0..3.8; in the base
    # asset 37 of them sit 1.9 m low (z -1.9..1.9). They stay hidden and archived, but nothing in the asset may
    # lie below ground (brief 5 / sp_render ground plane), so restore the documented placement by lifting any kept
    # first-pass object whose lowest vertex is below z=0 by exactly that amount.
    restored = []
    for n in moved:
        ob = bpy.data.objects[n]
        if ob.type != "MESH" or len(ob.data.vertices) == 0:
            continue
        mw = ob.matrix_world.copy()
        zmin = min((mw @ v.co).z for v in ob.data.vertices)
        if zmin < -1e-4:
            mw.translation.z += -zmin
            ob.matrix_world = mw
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
