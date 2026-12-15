"""Krach atrium, Sasaki 9411. Apply to 17b1cb39 with -- output.blend."""
import bpy,bmesh,math,hashlib,sys
from mathutils import Matrix,Vector
from pathlib import Path
from math import sin,cos,pi

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='17b1cb39be2ec7cb4bf6ab2048fa655d4d1a37a957c08c5d268e27efbc62821b'
anchor=bpy.data.objects['Refinement 0 Finished floor Porcelain.001']
# Limit the replacement to the lounge group on the ground floor.
for o in list(bpy.context.scene.objects):
    if o.name=='Glazed vase':
        bpy.data.objects.remove(o,do_unlink=True)
        continue
    if not o.name.startswith(tuple('Fitout 0 '+k for k in ('Area rug','Rug binding','Upholstery',
            'Chairs','Books ','Brass legs','Cocktail table'))+('Fitout Detail Stem',)):
        continue
    bm=bmesh.new()
    bm.from_mesh(o.data)
    drop=set()
    for v in bm.verts:
        x,y,z=o.matrix_world@v.co
        if -18.1<x<-12.4 and -9.6<y<-5.25 and z<1.4:
            drop.add(v)
    assert all(w in drop for v in drop for e in v.link_edges for w in e.verts),o.name
    bmesh.ops.delete(bm,geom=list(drop),context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
# The entry-level landing duplicated the uncut porcelain slab at z=.265.
landing=bpy.data.objects['Refinement 0 Landing Porcelain.001']
bm=bmesh.new()
bm.from_mesh(landing.data)
lower=[v for v in bm.verts if (landing.matrix_world@v.co).z<.3]
assert len(lower)==8
bmesh.ops.delete(bm,geom=lower,context='VERTS')
bm.to_mesh(landing.data)
bm.free()
landing.data.update()
# Shift the planter and all seven branches out of the reception path.
for name in ['Planter.020']+[f'{kind}.{j}' for j in range(140,147) for kind in ('Leaves','Branch')]:
    bpy.data.objects[name].location.y+=1.12
# Raise the old low pendant above head height while retaining the ceiling fixing.
for name in ('Shade','Rim','Stem.003'):
    o=bpy.data.objects[name]
    for v in o.data.vertices:
        p=o.matrix_world@v.co
        if p.z<2.2:
            p.z+=1.42
            v.co=o.matrix_world.inverted()@p
for o in bpy.context.scene.objects:
    if o.type=='LIGHT' and (o.matrix_world.translation-Vector((-15,-7.6,1.9))).length<.6:
        o.location.z+=1.42
mats=[bpy.data.materials[n] for n in ('Bronze frames','Stainless','Walnut','Limestone trim','Oak')]
for name,rgb in [('Saffron',(.69,.321,.071)),('Pebble',(.245,.211,.186)),('Flannel',(.108,.095,.094)),
                 ('Parchment',(.632,.541,.422)),('Graphite terrazzo',(.129,.13,.145))]:
    mat=bpy.data.materials.new('Krach '+name)
    mat.diffuse_color=(*rgb,1)
    nt=mat.node_tree
    bs=nt.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['Roughness'].default_value=.72
    if name in ('Pebble','Flannel'):
        noise=nt.nodes.new('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value=93
        ramp=nt.nodes.new('ShaderNodeValToRGB')
        for knot,s in zip(ramp.color_ramp.elements,(.33,1.65)):
            knot.color=(*(a*s for a in rgb),1)
        nt.links.new(noise.outputs['Fac'],ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'],bs.inputs['Base Color'])
    mats.append(mat)
def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=32 if r>.3 else 10,cap_ends=True,radius1=r,radius2=r,
                                   depth=axis.length,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def place(name,x,y,z,data=None,seat=False,angle=0,bevel=0):
    if data is None:
        data=bpy.data.meshes.new(name)
        for mat in mats:
            data.materials.append(mat)
        bm.to_mesh(data)
        bm.free()
        data.update()
    o=bpy.data.objects.new('Krach lobby '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(angle,4,'Z')
    if seat:
        o['campus_id']='krach/atrium/'+name
        o['campus_role'],o['campus_action']='seat','sit'
    if bevel:
        m=o.modifiers.new('Soft seam','BEVEL')
        m.width=bevel
        m.segments=3
    return o


# Long, low back-to-back blocks with ochre ends on small black feet.
modules={}
for i in range(7):
    for side in (-1,1):
        material=5 if i in (0,6) else (7 if (i+side)%3 else 6)
        if material not in modules:
            bm=bmesh.new()
            box(0,0,-.205,.846,.656,.298,material)
            box(0,0,-.049,.842,.654,.098,material)
            for x in (-.341,.341):
                for y in (-.244,.244):
                    rod((x,y,-.445),(x,y,-.348),.027,0)
        o=place(f'bench-{i+1}-'+('north' if side>0 else 'south'),-17.59+i*.858,
                -7.85+side*.336,.71,modules.get(material),True,0 if side>0 else pi,.021)
        modules[material]=o.data
bm=bmesh.new()
for i in (1,2,4,5):
    box(-17.59+i*.858,-7.85,.875,.849,.144,.451,7)
for x in (-19.43,-10.14,-3.82):
    box(x,-8.07,.268,.357,10.38,.004,9)
place('backs and terrazzo bands',0,0,0,bevel=.019)

# Rounded knitted stools and paired circular laptop tables.
ottomans={}
for i,(x,y,m) in enumerate([(-19.39,-9.45,6),(-18.49,-9.72,7),(-19.11,-8.51,6),(-16.12,-9.87,7)]):
    if m not in ottomans:
        bm=bmesh.new()
        rings=[]
        for z,r in [(-.432,.297),(-.409,.345),(-.315,.358),(-.081,.336),(-.019,.301),(0,.237)]:
            rings.append([bm.verts.new((r*cos(k*pi/10),r*sin(k*pi/10),z)) for k in range(20)])
        for a,b in zip(rings,rings[1:]):
            for k in range(20):
                f=bm.faces.new((a[k-1],a[k],b[k],b[k-1]))
                f.material_index=m
                f.smooth=True
        bm.faces.new(rings[0][::-1]).material_index=m
        bm.faces.new(rings[-1]).material_index=m
    ottomans[m]=place(f'pouf-{i+1}',x,y,.697,ottomans.get(m),True).data
bm=bmesh.new()
for x,y in [(-18.86,-10.53),(-16.97,-9.88)]:
    rod((x,y,.265),(x,y,.296),.279,1)
    rod((x,y,.287),(x,y,.828),.044,1)
    rod((x,y,.825),(x,y,.87),.443,2)
place('disc tables',0,0,0,bevel=.006)

# The glazed side has low shells on splayed metal legs.
for i,(x,a,m) in enumerate([(-23.52,-.29,8),(-22.04,.26,5),(-19.49,-.36,8),(-18.16,.31,5)]):
    bm=bmesh.new()
    for dx in (-1,1):
        for dy in (-1,1):
            rod((dx*.324,dy*.32,-.436),(dx*.258,dy*.195,-.074),.017,1)
    box(0,0,-.059,.706,.622,.118,m)
    for k in range(5):
        box(0,-.279-.036*k,.035+.083*k,.718+.019*k,.122,.112,m)
    for side in (-1,1):
        box(side*.345,-.061,.038,.074,.427,.149,m)
    place(f'window-{i+1}',x,-12.127,.701,seat=True,angle=a,bevel=.038)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
