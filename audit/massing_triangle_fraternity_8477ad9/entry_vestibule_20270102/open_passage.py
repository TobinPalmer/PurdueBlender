import bpy,bmesh
from mathutils import Vector
S=-219.31; ZT=3.82; F=1.2
def islands(bm):
    seen=set()
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); isl=[v]
        while st:
            a=st.pop()
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b); isl.append(b)
        yield isl
log=[]
for o in [o for o in bpy.data.objects if o.name.startswith('Measured exterior trim and glazing |')]:
    assert o.data.users==1
    mw=o.matrix_world; mi=mw.inverted(); bm=bmesh.new(); bm.from_mesh(o.data); changed=False
    for isl in list(islands(bm)):
        P=[mw@v.co for v in isl]
        lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
        if not (lo[0]>-280.35 and hi[0]<-279.5 and hi[1]>S+0.01 and lo[1]<-217.9 and lo[2]<ZT and hi[2]>F+0.01): continue
        faces={f for v in isl for f in v.link_faces}
        def dup():
            r=bmesh.ops.duplicate(bm,geom=list(isl)+list({e for v in isl for e in v.link_edges})+list(faces))
            return [g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
        def clampz(vs,zlo=None,zhi=None):
            for v in vs:
                p=mw@v.co
                if zlo is not None and p.z<zlo: p.z=zlo
                if zhi is not None and p.z>zhi: p.z=zhi
                v.co=mi@p
        # part kept beside the vestibule, clipped at its south wall
        if lo[1]<S-0.01:
            side=dup()
            for v in side:
                p=mw@v.co; p.y=min(p.y,S); v.co=mi@p
            clampz(side,zhi=ZT)
        if lo[2]<F: clampz(dup(),zhi=F)
        if hi[2]>ZT: clampz(isl,zlo=ZT)
        else: bmesh.ops.delete(bm,geom=isl,context='VERTS')
        changed=True; log.append((o.name.split('| ')[-1],[round(a,2) for a in lo],[round(a,2) for a in hi]))
    if changed: bm.to_mesh(o.data); o.data.update()
    bm.free()
print('CUT',len(log)); [print('CUT',l) for l in log]
bpy.context.view_layer.update()
def ray(a,b):
    dg=bpy.context.evaluated_depsgraph_get(); a=Vector(a); d=Vector(b)-a
    h=bpy.context.scene.ray_cast(dg,a,d.normalized(),distance=d.length)
    return (h[4].name,[round(x,2) for x in h[1]]) if h[0] else None
for y in(-218.0,-217.7,-217.4,-217.15):
    for z in(1.4,2.0,2.8):
        print('RAY',y,z,ray((-279.1,y,z),(-282.4,y,z)))
for x in(-279.0,-279.6,-280.5,-281.5,-282.3):
    for y in(-217.9,-217.4):
        h=ray((x,y,2.5),(x,y,-1)); print('FLOOR',x,y,h and (h[0][:40],h[1][2]))
o=bpy.data.objects['Triangle_SouthWest_Walls']; n0=len(o.data.polygons)
for i,(lo,hi) in enumerate((((-280.2,-218.33,1.2),(-279.4,-217.90,3.8)),((-282.42,-218.27,1.2),(-280.15,-217.90,3.8)))):
    me=bpy.data.meshes.new('cutter'); x0,y0,z0=lo; x1,y1,z1=hi
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(o.data.materials[0])
    c=bpy.data.objects.new('cutter',me); bpy.context.scene.collection.objects.link(c)
    m=o.modifiers.new('cut','BOOLEAN'); m.operation='DIFFERENCE'; m.solver='EXACT'; m.object=c
    bpy.context.view_layer.objects.active=o
    with bpy.context.temp_override(object=o): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(c); bpy.data.meshes.remove(me)
bpy.context.view_layer.update()
print('POLY',n0,len(o.data.polygons),[m.name for m in o.data.materials])
for y in(-218.6,-218.2,-218.0,-217.7,-217.4):
    for z in(1.35,2.2,3.0):
        print('R',y,z,ray((-279.1,y,z),(-282.2,y,z)))
bpy.ops.wm.save_as_mainfile(filepath='/tmp/fixed3.blend',compress=True,copy=True)
