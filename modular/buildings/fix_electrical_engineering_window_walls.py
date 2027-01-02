# blender -b electrical_engineering.blend --python this.py -- OUT.blend
import bpy,bmesh,mathutils,hashlib,sys,functools,time
P_=functools.partial(print,flush=True)
V=mathutils.Vector
def panes():
    out=[]
    for ob in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('BHEE_Ext_') and '_Win_glass' in o.name]:
        bm=bmesh.new(); bm.from_mesh(ob.data); bm.transform(ob.matrix_world); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        bm.verts.ensure_lookup_table(); seen=set()
        for v in bm.verts:
            if v in seen: continue
            st=[v]; seen.add(v); comp=[]
            while st:
                a=st.pop(); comp.append(a)
                for e in a.link_edges:
                    b=e.other_vert(a)
                    if b not in seen: seen.add(b); st.append(b)
            faces={f for a in comp for f in a.link_faces}
            f=max(faces,key=lambda f:f.calc_area()); n=f.normal.copy(); n.z=0; n.normalize()
            t=V((-n.y,n.x,0))
            ts=[a.co.dot(t) for a in comp]; ns=[a.co.dot(n) for a in comp]; zs=[a.co.z for a in comp]
            out.append((n,t,min(ts),max(ts),(min(ns)+max(ns))/2,min(zs),max(zs)))
        bm.free()
    return out
def walls(): return [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('BHEE_Int_') and 'PlanInt_wall' in [m.name for m in o.data.materials if m]]
def blocked(P):
    dg=bpy.context.evaluated_depsgraph_get()
    from mathutils.bvhtree import BVHTree
    trees=[]
    for o in walls():
        bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    bad=0
    for n,t,a,b,d,z0,z1 in P:
        hit=False
        for i in (.2,.5,.8):
            for j in (.2,.5,.8):
                p=t*(a+(b-a)*i)+n*d+V((0,0,z0+(z1-z0)*j))
                if any(tr.ray_cast(p-n*0.45,n,0.9)[0] for tr in trees): hit=True
        bad+=hit
    return bad
def sig(o): return hashlib.sha1(repr([tuple(v.co) for v in o.data.vertices]).encode()).hexdigest()
P=panes(); P_("PANES",len(P),"blocked_before",blocked(P))
others={o.name:sig(o) for o in bpy.data.objects if o.type=='MESH' and o not in walls()}
bm=bmesh.new()
for n,t,a,b,d,z0,z1 in P:
    vs=[]
    for tt in (a-0.01,b+0.01):
        for nn in (d-0.5,d+0.5):
            for z in (z0-0.01,z1+0.01):
                vs.append(bm.verts.new(t*tt+n*nn+V((0,0,z))))
    bmesh.ops.convex_hull(bm,input=vs)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
me=bpy.data.meshes.new('cut'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials['PlanInt_wall'])
cut=bpy.data.objects.new("zz_cutter",me); bpy.context.scene.collection.objects.link(cut)
bpy.context.view_layer.update()
changed=[]
for o in walls():
    P_('start',o.name,len(o.data.polygons),time.process_time()); before=len(o.data.polygons)
    m=o.modifiers.new("c",'BOOLEAN'); m.operation='DIFFERENCE'; m.object=cut; m.solver='MANIFOLD'
    dg=bpy.context.evaluated_depsgraph_get()
    new=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.remove(m)
    # keep original mesh where no window touches it
    def vol(me):
        b=bmesh.new(); b.from_mesh(me); v=b.calc_volume(); b.free(); return v
    old=o.data
    if len(new.polygons)!=before:
        P_("CUT",o.name,before,len(new.polygons),round(vol(old),1),round(vol(new),1))
        name=old.name; old.name=name+"_old"; new.name=name; o.data=new; bpy.data.meshes.remove(old); changed.append(o.name)
    else: bpy.data.meshes.remove(new)
bpy.data.objects.remove(cut); bpy.data.meshes.remove(me)
P_("blocked_after",blocked(P),"changed",len(changed))
P_("others_unchanged",all(sig(bpy.data.objects[k])==v for k,v in others.items()))
for k in changed: P_("invalid_fixed",k,bpy.data.objects[k].data.validate(), [m.name for m in bpy.data.objects[k].data.materials if m])
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=True,copy=True)
