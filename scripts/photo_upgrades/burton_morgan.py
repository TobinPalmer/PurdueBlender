"""Morgan Center. Run on 94973ec0 with -- output.blend."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='94973ec004b636ca367b1a72d197f0997f82b9d7317db52069c43fd5e95e261c'
frame=Matrix.Translation((12.695,-15.202,0))@Matrix.Rotation(math.atan2(39.933,-5.048),4,'Z')
anchor=bpy.data.objects['MRGN_Trim_MRGN_BrushedSteel']
mats=[bpy.data.materials['MRGN_'+m] for m in ('AnodizedAlum','BrushedSteel','Glass_Int','DarkZinc','LEDWarm','OakWood','BlueSteel')]
bm=bmesh.new()
def put(name,at,data=None,door=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('MRGN '+name)
        for mat in mats:data.materials.append(mat)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('MRGN '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)
    if door:
        o['campus_id']='mrgn/east/'+name
        o['campus_role'],o['campus_action']='door','swing'
        o['campus_axis'],o['campus_open_deg']='Z',90.
    return data
def paint(vs,m):
    for v in vs:
        for f in v.link_faces:f.material_index=m
def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts'],m)
def rod(a,b,r,m,n=12):
    vec=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@vec.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=n,radius1=r,radius2=r,depth=vec.length,cap_ends=True,matrix=mat)['verts'],m)

# Remove the fixed panel, shoe, top rail and handle, leaving transoms in place.
bays=(4.,10.20,15.90,24.45,29.80,34.80)
def remove(obj,expected,match):
    b=bmesh.new()
    b.from_mesh(obj.data)
    xf=frame.inverted()@obj.matrix_world
    dead=[]
    for v in b.verts:
        if v.tag:continue
        group={v}
        queue=[v]
        while queue:
            a=queue.pop()
            a.tag=True
            for e in a.link_edges:
                u=e.other_vert(a)
                if u not in group:group.add(u);queue.append(u)
        pts=[xf@u.co for u in group]
        if match(sum(pts,Vector())/len(pts),pts):dead.append(group)
    print(obj.name,len(dead))
    assert len(dead)==expected
    bmesh.ops.delete(b,geom=[v for group in dead for v in group],context='VERTS')
    b.to_mesh(obj.data)
    b.free()
def front(c,pts):
    return any(all(sa+.159<x<sa+1.371 and 4.689<y<4.751 and f+.031<z<f+2.341 for x,y,z in pts)
               for sa in bays[:-1] for f in (.12,4.55))
remove(bpy.data.objects['MRGN_Trim_MRGN_AnodizedAlum'],120,front)
remove(bpy.data.objects['MRGN_GlassInt_MRGN_Glass_Int'],10,front)
remove(anchor,60,lambda c,pts:any(all(a+1.219<x<a+1.271 and 4.769<y<4.821 for x,y,z in pts) for a in bays[:-1]))
data=None
for floor,(z,ceiling) in enumerate(((.12,4.10),(4.55,8.05)),1):
    for n,(a,b) in enumerate(zip(bays,bays[1:]),1):
        if data is None:
            box(.592,0,.096,1.184,.045,.128,0)
            box(.592,0,2.30,1.184,.045,.08,0)
            box(.592,0,1.21,1.148,.01,2.1,2)
            for x in (.009,1.175):box(x,0,1.21,.018,.031,2.10,0)
            for side in (-1,1):
                rod((1.055,side*.072,.91),(1.055,side*.072,1.43),.014,1)
                for h in (.95,1.39):rod((1.055,side*.005,h),(1.055,side*.072,h),.011,1)
            for h in (.33,1.95):rod((0,0,h-.055),(0,0,h+.055),.012,1)
        data=put(f'level-{floor}-suite-{n}',(a+.183,4.72,z),data,True)
        # Hood the exposed white stripe so the warm light washes the ceiling.
        mid=(a+b)*.5
        box(mid,4.874,ceiling-.389,b-a-.20,.108,.042,0)
        box(mid,4.918,ceiling-.33,b-a-.20,.020,.076,3)
        box(mid,4.917,ceiling-.28,b-a-.20,.022,.024,0)
        lamp=bpy.data.objects[f'L_EastCorr_{floor}F_{n-1}']
        lamp.location=frame@Vector((mid,4.892,ceiling-.26))
        lamp.rotation_euler=(math.radians(144),0,math.atan2(39.933,-5.048))
        lamp.data.energy=50*(b-a)
        lamp.data.size=b-a-.40
        lamp.data.size_y=.11
        lamp.data.color=(1,.54,.15)
        lamp['fixture_id']=f'mrgn/east/{floor}/cove-{n}'
        centre=Vector((mid,4.88,ceiling-.35))
        bmesh.ops.translate(bm,verts=list(bm.verts),vec=-centre)
        put(f'Cove {floor}-{n}',centre)
mat=bpy.data.materials['MRGN_CarpetCorridor']
br=next(n for n in mat.node_tree.nodes if n.type=='TEX_BRICK')
for key in ('Color1','Color2','Mortar'):
    inp=br.inputs[key]
    inp.default_value=(*[v*.50 for v in inp.default_value[:3]],1)
br.inputs['Mortar Size'].default_value=.002

# Recover continuous tread surfaces across the top transition and intermediate gaps.
frame=Matrix.Translation((-11.487,-29.185,0))@Matrix.Rotation(math.atan2(2.835,23.388),4,'Z')
remove(bpy.data.objects['MRGN_Int_MRGN_OakWood'],132,lambda c,pts:all(6.45<x<13.45 and 9.649<y<11.051 for x,y,z in pts))
# Adjust the two toe ends below the first new tread.
steel=bpy.data.objects['MRGN_Trim_MRGN_BlueSteel']
xf=frame.inverted()@steel.matrix_world
for v in steel.data.vertices:
    x,y,z=xf@v.co
    if abs(x-13.45)<.001 and 9.70<y<11 and abs(z-.36)<.001:
        v.co=xf.inverted()@Vector((x,y,.157))

# Re-seat the ten existing handrail posts on the new tread elevations.
xf=frame.inverted()@anchor.matrix_world
changed=0
for v in anchor.data.vertices:
    x,y,z=xf@v.co
    for k in (0,5,11,16,21):
        centre=6.45+7*(k+.5)/22
        if abs(x-centre)<.021 and (9.649<y<9.693 or 11.019<y<11.063) and abs(z-(4.558-k*4.43/22))<.001:
            v.co=xf.inverted()@Vector((x,y,4.55-math.floor((centre-6.45)/.28)*4.43/25))
            changed+=1
assert changed==120,changed
for j in range(25):
    x=6.45+7*j/25
    z=4.55-4.43*j/25
    box(x+.14,10.35,z-.037,.28,1.4,.074,5)
    box(x+.25,10.35,z+.001,.024,1.15,.002,3)
box(6.425,10.35,4.513,.05,1.4,.074,5)
put('Atrium oak flight',(0,0,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
