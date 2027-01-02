import bpy,math,bmesh
from mathutils import Vector
XC,YC=295.6,-80.0; W=0.60; R=0.95
coll=bpy.data.collections['Asset_pi_kappa_phi_50e4645']
ref=bpy.data.objects['PKP_ExtTrim_LimestoneTrim']
def labels(): return sorted((o.name,o.data.body,tuple(round(c,4) for c in o.matrix_world.translation)) for o in bpy.data.objects if o.type=='FONT')
before=labels(); n0=len(bpy.data.objects)
assert not [o for o in bpy.data.objects if 'Monument' in o.name]
def mat(n,rgb,rough=.75,metal=0):
    m=bpy.data.materials.new('PKP_Monument_'+n); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*rgb,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    return m
stone=mat('CastStone',(.36,.34,.30),.9); base=mat('Base',(.28,.26,.22),.95); black=mat('BlackBand',(.008,.008,.009),.55)
gold=mat('EngravedBronze',(.14,.10,.035),.4,.6); white=mat('ScriptWhite',(.75,.74,.70),.5); dark=mat('IncisedDark',(.015,.014,.013),.7)
depth=lambda s:0.10+math.sqrt(R*R-s*s)-math.sqrt(R*R-W*W)
def front(s,z,off=0): return Vector((XC-depth(max(-W,min(W,s)))-off,YC-s,z))
def add(name,me,m):
    me.materials.clear(); me.materials.append(m); me.validate()
    o=bpy.data.objects.new('PKP_Site_Monument_'+name,me); coll.objects.link(o)
    if ref.parent: o.parent=ref.parent; o.matrix_parent_inverse=ref.parent.matrix_world.inverted()
    return o
def prism(name,z0,z1,m,grow=0.0,n=32):
    ss=[-W+2*W*i/n for i in range(n+1)]
    out=[(XC-depth(s)-grow, YC-s*(1+grow/W)) for s in ss]+[(XC+depth(s)+grow, YC-s*(1+grow/W)) for s in reversed(ss)]
    bm=bmesh.new()
    lo=[bm.verts.new((x,y,z0)) for x,y in out]; hi=[bm.verts.new((x,y,z1)) for x,y in out]
    bm.faces.new(lo); bm.faces.new(hi[::-1]); k=len(out)
    for i in range(k): bm.faces.new((lo[i],lo[(i+1)%k],hi[(i+1)%k],hi[i]))
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); add(name,me,m)
def slab(name,hx,hy,z0,z1,m):
    v=[(XC+sx*hx,YC+sy*hy,z) for z in (z0,z1) for sx,sy in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    f=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); add(name,me,m)
def text(name,body,size,left,z,m,shear=0.0,center=False,maxw=1.06):
    cu=bpy.data.curves.new('t','FONT'); cu.body=body; cu.size=size; cu.shear=shear; cu.align_x='CENTER' if center else 'LEFT'
    o=bpy.data.objects.new('tmp',cu); bpy.context.scene.collection.objects.link(o)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces)
    bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=1); bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    xs=[v.co.x for v in me.vertices]; k=min(1.0,maxw/(max(xs)-min(xs)))
    for v in me.vertices: v.co=front((0 if center else left)+v.co.x*k, z+v.co.y, 0.014)
    me.update()
    if me.polygons[0].normal.x>0: me.flip_normals()
    add(name,me,m)
slab('Plinth',0.46,0.82,0.0,0.20,base)
prism('Body',0.20,2.05,stone)
prism('Band',0.80,1.12,black,grow=0.004)
prism('Cap',2.05,2.09,stone,grow=0.012)
for i,(t,z) in enumerate([('PI',1.74),('KAPPA',1.49),('PHI',1.24)]): text('Name%d'%i,t,0.25,-0.45,z,gold,maxw=0.90)
text('Chapter','Omega Chapter',0.165,0,0.91,white,shear=0.35,center=True,maxw=0.92)
text('Founded','FOUNDED 1922',0.115,0,0.60,dark,center=True,maxw=0.86)
text('Address','330 N. GRANT',0.115,0,0.41,dark,center=True,maxw=0.86)
bpy.context.view_layer.update()
assert labels()==before
print('LABELS_UNCHANGED added',len(bpy.data.objects)-n0)
bpy.ops.wm.save_as_mainfile(filepath='/tmp/out/pi_kappa_phi_50e4645.blend',compress=True,copy=True)
