

# ----------------------------------------------------------------------------------------------
# First-pass exterior shell to delete (every other first-pass object is kept by name)
# ----------------------------------------------------------------------------------------------

DELETE_PREFIXES = (
    'WTHR_PerimeterWall_', 'WTHR_LimestoneBase', 'WTHR_StringCourse', 'WTHR_WindowStoneJamb',
    'WTHR_WindowStoneHeadSill', 'WTHR_WindowGlass', 'WTHR_WindowSash', 'WTHR_WindowMullion',
    'WTHR_StonePilaster', 'WTHR_PilasterBase', 'WTHR_PilasterCapital', 'WTHR_MainEntry_',
    'WTHR_Chemistry', 'WTHR_EngravedName_', 'WTHR_CopperCornice', 'WTHR_CorniceMolding', 'WTHR_RoofDeck',
    'WTHR_Rooftop',   # first-pass air handlers, louvers, lids and fan cowls: no LiDAR/aerial support (C7, p5b)
    # first-pass Floor-5 lab benches/fume hoods (r04 WTHR-R03-01): Floor 5 is an open CAD column-grid attic
    # with 0 wet-lab rooms, so these 6 base objects must be deleted rather than left floating in the light courts.
    'WTHR_LabBaseCabinet_F5', 'WTHR_LabBenchTop_F5',
    'WTHR_FumeHoodBody_F5', 'WTHR_FumeHoodSash_F5', 'WTHR_FumeHoodSill_F5', 'WTHR_FumeHoodMullion_F5',
)
# first-pass objects that are handled without a Builder accumulator (moved, re-placed or relabelled)
HANDLED_SUBSTR = ('Rooftop', 'Molecular', 'CafeLabel', 'CubbyNumber', 'DisplayTitle', 'DisplaySubtitle',
                  'AssetRoot')
Z_MIN_OK = -0.621


def parse_args():
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ap = argparse.ArgumentParser(prog='build_wetherill_laboratory_of_chemistry_second_pass')
    ap.add_argument('--base', default=BASE_DEFAULT)
    ap.add_argument('--out', default=OUT_DEFAULT)
    ap.add_argument('--no-save', action='store_true')
    return ap.parse_args(argv)


def resolve_base(base):
    if not os.path.exists(base):
        if os.path.abspath(base) == os.path.abspath(BASE_DEFAULT) and os.path.exists(OUT_DEFAULT) and \
                sha256(OUT_DEFAULT) == BASE_SHA:
            import shutil
            os.makedirs(os.path.dirname(BASE_DEFAULT), exist_ok=True)
            shutil.copy2(OUT_DEFAULT, BASE_DEFAULT)
            log('base restored from the committed first-pass asset')
        else:
            raise RuntimeError('base asset missing: ' + base)
    h = sha256(base)
    if h != BASE_SHA:
        raise RuntimeError('base SHA mismatch: %s (expected %s)' % (h, BASE_SHA))
    return base


def world_bbox(o):
    if o.type not in ('MESH', 'CURVE', 'FONT', 'SURFACE', 'META'):
        return None
    pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
    return (min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts),
            max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))


def delete_first_pass_shell(coll, root):
    dels = sorted(o.name for o in coll.all_objects if o.name.startswith(DELETE_PREFIXES))
    dset = set(dels)
    # keep the world placement of any surviving child of a deleted object
    for n in dels:
        o = bpy.data.objects.get(n)
        for ch in list(o.children) if o else []:
            if ch.name not in dset:
                mw = ch.matrix_world.copy()
                ch.parent = root
                ch.matrix_world = mw
    for n in dels:
        o = bpy.data.objects.get(n)
        if o is not None:
            bpy.data.objects.remove(o, do_unlink=True)
    log('first-pass shell objects deleted:', len(dels))
    return dset


def remove_temp_ids():
    n = 0
    for o in [o for o in bpy.data.objects if o.name.startswith('_tmp')]:
        bpy.data.objects.remove(o, do_unlink=True)
        n += 1
    for coll_ in (bpy.data.curves, bpy.data.meshes):
        for d in [d for d in coll_ if d.name.startswith('_tmp') and d.users == 0]:
            coll_.remove(d)
    log('temporary objects removed:', n)


def check_kept(first_names, deleted, B):
    missing = [n for n in first_names if n not in deleted and bpy.data.objects.get(n) is None]
    if missing:
        raise RuntimeError('first-pass objects lost: %d %s' % (len(missing), missing[:20]))
    untouched = [n for n in first_names if n not in deleted and n not in B.accs and
                 not any(s in n for s in HANDLED_SUBSTR)]
    log('first-pass objects kept:', len(first_names) - len(deleted), '| rebuilt by name:',
        len([n for n in first_names if n in B.accs]), '| untouched:', len(untouched))
    for i in range(0, len(untouched), 6):
        log('  untouched:', ', '.join(untouched[i:i + 6]))


def check_bounds(coll):
    bpy.context.view_layer.update()
    low = []
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    for o in coll.all_objects:
        bb = world_bbox(o)
        if bb is None:
            continue
        for i in range(3):
            lo[i] = min(lo[i], bb[i])
            hi[i] = max(hi[i], bb[i + 3])
        if bb[2] < Z_MIN_OK:
            low.append((o.name, round(bb[2], 3)))
    log('min z violations (< %.3f):' % Z_MIN_OK, len(low), low[:12])
    log('asset bounds: (%.2f, %.2f, %.2f) .. (%.2f, %.2f, %.2f)' % tuple(lo + hi))
    return low


def adopt_orphans(coll, root):
    n = 0
    for o in list(coll.all_objects):
        if o is root:
            continue
        if o.parent is None:
            mw = o.matrix_world.copy()
            o.parent = root
            o.matrix_world = mw
            n += 1
    for o in list(root.children_recursive):
        if len(o.users_collection) == 0:
            coll.objects.link(o)
            n += 1
    log('objects re-parented or linked:', n)


def purge():
    try:
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as e:
        log('orphans_purge operator failed (%s); manual purge' % e)
    for _ in range(3):
        for coll_ in (bpy.data.meshes, bpy.data.materials, bpy.data.curves, bpy.data.node_groups,
                      bpy.data.textures, bpy.data.images):
            for d in [d for d in coll_ if d.users == 0 and not d.use_fake_user]:
                coll_.remove(d)


def summary(coll):
    objs = list(coll.all_objects)
    meshes = {o.data for o in objs if o.type == 'MESH'}
    faces = sum(len(m.polygons) for m in meshes)
    verts = sum(len(m.vertices) for m in meshes)
    file_imgs = [i.name for i in bpy.data.images if i.source in ('FILE', 'SEQUENCE', 'MOVIE')]
    log('objects in asset collection:', len(objs), '| mesh objects:', len([o for o in objs if o.type == 'MESH']),
        '| unique meshes:', len(meshes), '| faces:', faces, '| verts:', verts)
    log('materials:', len(bpy.data.materials), '| libraries:', len(bpy.data.libraries), '| file images:',
        file_imgs)
    if len(bpy.data.libraries):
        raise RuntimeError('linked libraries present')
    if file_imgs:
        raise RuntimeError('file-based images present: %s' % file_imgs)


def main():
    args = parse_args()
    base = resolve_base(args.base)
    out = os.path.abspath(args.out)
    log('base', base)
    bpy.ops.wm.open_mainfile(filepath=base, load_ui=False)
    coll = bpy.data.collections[COLL]
    root = bpy.data.objects[ROOT]
    log('scene', bpy.context.scene.name, '| root matrix_world', [list(r) for r in root.matrix_world])
    first_names = sorted(o.name for o in coll.all_objects)
    log('first-pass objects in the asset collection:', len(first_names))
    deleted = delete_first_pass_shell(coll, root)
    B = Builder(coll, root)
    steps = [('exterior faces', lambda: build_exterior_faces(B)), ('pavilion', lambda: build_pavilion(B)),
             ('roof and courts', lambda: build_roof(B)),
             ('slabs', lambda: build_slabs(B)), ('stairs and cores', lambda: build_stairs_and_cores(B)),
             ('partitions', lambda: build_partitions(B)), ('lobby', lambda: build_lobby(B)),
             ('WTHR 200', lambda: build_hall200(B)), ('room 120', lambda: build_room120(B)),
             ('Leighty Commons', lambda: build_commons(B)), ('281 lounge', lambda: build_commons_west(B)),
             ('Mellon Library', lambda: build_mellon_library(B)),
             ('labs', lambda: build_labs(B)),
             ('ceilings and lights', lambda: build_ceilings_and_lights(B)),
             ('corridor trim', lambda: build_corridor_trim(B)), ('flush', B.flush),
             ('commons fonts', relocate_commons_fonts), ('sculpture', hang_sculpture),
             ('temporary ids', remove_temp_ids)]
    for (label, fn) in steps:
        t = time.time()
        fn()
        log('step %-20s %.1fs' % (label, time.time() - t))
    check_kept(first_names, deleted, B)
    adopt_orphans(coll, root)
    check_bounds(coll)
    purge()
    summary(coll)
    if args.no_save:
        log('--no-save: asset not written')
        return
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    log('saved', out, '| %.2f MB' % (os.path.getsize(out) / 1048576.0), '| sha256', sha256(out))


if __name__ == '__main__':
    main()
