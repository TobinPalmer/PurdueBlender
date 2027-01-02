"""Brees 1F Open Study: give each high-back study booth its facing seat and screen (Garmong 2019 photos, source S08)."""
import bpy,bmesh,sys,math,mathutils
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=args[0],load_ui=False)
o=bpy.data.objects['BRES_Interior_1F_Furnishings']; M=o.matrix_world
T=math.radians(2.735); R=mathutils.Matrix.Rotation(-T,4,'Z')
to_uv=R@M; back=to_uv.inverted()
bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
seen=set(); isl=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); vs=[]
    while st:
        a=st.pop(); vs.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b.index not in seen: seen.add(b.index); st.append(b)
    w=[M@x.co for x in vs]
    lo=[min(p[i] for p in w) for i in range(3)]; hi=[max(p[i] for p in w) for i in range(3)]
    isl.append((lo,hi,vs))
def mat(vs): return o.data.materials[vs[0].link_faces[0].material_index].name[5:]
units=[]
for lo,hi,vs in isl:
    if -17.2<lo[0] and hi[0]<-13.8 and 15.5<lo[1] and hi[1]<25.6:
        u=[(to_uv@x.co).x for x in vs]
        units.append((lo,hi,vs,min(u),max(u),(lo[1]+hi[1])/2,mat(vs)))
for l in sorted(units,key=lambda l:l[5]): print('ISL',[round(a,2) for a in l[0]],[round(a,2) for a in l[1]],round(l[3],2),round(l[4],2),l[6])
if len(args)>1:
    tables=[l for l in units if l[6]=='White_Laminate' and l[0][2]>0.7]
    assert len(tables)==3
    added=[]
    for t in tables:
        c=(t[3]+t[4])/2
        group=[l for l in units if abs(l[5]-t[5])<0.9 and l[4]<=t[3]+0.15 and l[6] in ('Taupe_Fabric','Charcoal_Fabric')]
        assert any(l[6]=='Taupe_Fabric' for l in group) and any(l[6]=='Charcoal_Fabric' for l in group),[l[6] for l in group]
        faces={f for l in group for v in l[2] for f in v.link_faces}
        geom=bmesh.ops.duplicate(bm,geom=list(faces))['geom']
        nv=[g for g in geom if isinstance(g,bmesh.types.BMVert)]; nf=[g for g in geom if isinstance(g,bmesh.types.BMFace)]
        for v in nv:
            p=to_uv@v.co; p.x=2*c-p.x; v.co=back@p
        bmesh.ops.reverse_faces(bm,faces=nf)
        added.append((len(group),len(nf)))
    print('ADDED',added)
    bm.to_mesh(o.data); o.data.update()
    bpy.ops.wm.save_as_mainfile(filepath=args[1],compress=True)
