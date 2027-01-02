import bpy, bmesh
o = bpy.data.objects.get('Photographic revision 88')
if o:
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); kill = []; M = o.matrix_world
    for v in list(bm.verts):
        if v in seen: continue
        st = [v]; seen.add(v); vs = []
        while st:
            a = st.pop(); vs.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        if not vs[0].link_faces: continue
        name = o.data.materials[vs[0].link_faces[0].material_index].name
        pts = [M @ a.co for a in vs]
        cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2; cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
        if 'coal' not in name and -32 < cx < 13.5 and -4.6 < cy < 20.1 and max(p.z for p in pts) < 20: kill += vs
    n = len(kill); bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(o.data); bm.free(); print('stripped', n)
    bpy.ops.wm.save_mainfile(compress=True)
