"""Creighton atrium. Rebuild the discontinuous flight on f3b9237f. Pass -- output.blend."""
import bpy,bmesh,math,sys,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='f3b9237f311b4423b131944480a6da17e97f656cb8ca64c4f4fb1b9ec55489e0'
frame=Matrix.Translation((-437.0085,-672.0729,0))@Matrix.Rotation(math.radians(-.9685),4,'Z')
anchor=bpy.data.objects['CRTN_Interior_Architecture']
for obj,expected in ((anchor,39),(bpy.data.objects['CRTN_Glazing_Mullions'],12)):
    b=bmesh.new()
    b.from_mesh(obj.data)
    xf=frame.inverted()@obj.matrix_world
    dead=[]
    for v in b.verts:v.tag=False
    for v in b.verts:
        if v.tag:continue
        group={v}
        queue=[v]
        while queue:
            a=queue.pop()
            a.tag=True
            for edge in a.link_edges:
                u=edge.other_vert(a)
                if u not in group:group.add(u);queue.append(u)
        if len(group)!=8:continue
        vs=[xf@u.co for u in group]
        x,y,z=sum(vs,Vector())/8
        if ((6.86<x<12.04 and 8.30<y<13.66 and z<6.1) or
            (abs(y-6.22)<.002 and abs(z-4.815)<.002 and min(u.x for u in vs)<-29)):
            dead.extend(group)
    print(obj.name,len(dead)//8)
    assert len(dead)==8*expected
    bmesh.ops.delete(b,geom=dead,context='VERTS')
    b.to_mesh(obj.data)
    b.free()

mats=[bpy.data.materials['CRTN_'+m] for m in ('Int_AtriumTerrazzo','Int_WarmOak','Int_Chrome','Glass_Atrium',
    'Mullion_DarkBronze','Int_Stainless','Int_PlasterWhite','Int_FabricCharcoal','Int_QuartzCounter')]
bm=bmesh.new()
def place(name,at=(0,0,0),angle=0,data=None,seat=False):
    global bm
    if data is None:
        data=bpy.data.meshes.new('CRTN '+name)
        for m in mats:data.materials.append(m)
        bm.to_mesh(data)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('CRTN '+name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=frame@Matrix.Translation(at)@Matrix.Rotation(angle,4,'Z')
    if seat:
        o['campus_id']='crtn/atrium/'+name
        o['campus_role'],o['campus_action']='seat','sit'
    return data

def paint(verts,m):
    for v in verts:
        for f in v.link_faces:f.material_index=m

def box(x,y,z,w,d,h,m):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    verts=bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts']
    paint(verts,m)
    return verts

def rod(a,b,r,m,n=12):
    v=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=n,cap_ends=True,radius1=r,radius2=r,depth=v.length,matrix=mat)['verts'],m)

# Recess the balcony locally to provide a longer run and a level landing.
for a,b,end in ((-29.42,8.09,8.20),(8.09,10.81,6.66),(10.81,15.97,8.20)):
    vs=box((a+b)/2,(4.24+end)/2,4.815,b-a,end-4.24,.27,0)
    for v in vs:
        for f in v.link_faces:
            if all(p.co.z<4.69 for p in f.verts):f.material_index=1
for a,b in ((6.85,8.09),(10.81,12.05)):
    box((a+b)/2,8.14,5.005,b-a,.12,.09,4)
    box((a+b)/2,8.14,5.515,b-a,.02,.91,3)
    box((a+b)/2,8.14,6.01,b-a,.08,.06,1)
for x in (8.064,10.836):
    box(x,7.37,5.005,.044,1.42,.11,4)
    box(x,7.37,5.52,.018,1.42,.92,3)
    box(x,7.37,6.01,.051,1.42,.06,1)
place('overlook slab and returns')

rise=(4.95-.024)/28
run=.252
top=6.66
upper_end=top+13*run
lower_start=upper_end+.832
bottom=lower_start+13*run
def height(y):
    return 4.95-rise-(min(y,upper_end)-top+max(0,y-lower_start))*rise/run
def slope(x,a,b,w,z,h,m):
    for v in box(x,(a+b)/2,z,w,b-a,h,m):
        v.co.z+=height(v.co.y)
for i in range(27):
    depth=.832 if i==13 else run
    y=(bottom-i*run if i<=13 else upper_end-(i-14)*run)-depth/2
    z=.024+(i+1)*rise
    box(9.45,y,z-.045,2.41,depth,.09,0)
    box(9.45,y+depth/2-.022,z+.0008,2.41,.036,.0016,5)
    box(9.45,y,z-.102,2.40,depth-.018,.024,4)
for side in (-1,1):
    x=9.45+side*1.219
    for start,end,count in ((top,upper_end,4),(upper_end,lower_start,1),(lower_start,bottom,4)):
        slope(x,start,end,.088,.069,.335,5)
        slope(x,start,end,.064,1.204,.062,1)
        for i in range(count):
            a=start+i*(end-start)/count
            b=a+(end-start)/count
            slope(x,a+.006,b-.006,.021,.705,.936,3)
            for y in (a+.095,b-.095):
                rod((x-.056,y,height(y)+.16),(x+.056,y,height(y)+.16),.025,2)
            y=a+.21
            rod((x,y,height(y)+.96),(x-side*.096,y,height(y)+.96),.016,2)
            rod((x-side*.096,y,height(y)+.96),(x-side*.096,y,height(y)+1.043),.016,2)
        rod((x-side*.096,start,height(start)+1.043),(x-side*.096,end,height(end)+1.043),.023,2)
    box(x,bottom-.084,.119,.086,.165,.19,5)
    box(x,top-.015,5.416,.065,.03,1.126,5)
place('atrium flight and glass rails')

# BSA N36. Curved lime swivel shells on four chrome feet beside a white drum.
lime=bpy.data.materials.new('CRTN spring green upholstery')
lime.diffuse_color=(.118,.335,.036,1)
lime.use_nodes=True
bs=lime.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=lime.diffuse_color
bs.inputs['Roughness'].default_value=.73
mats.append(lime)
box(0,0,.004,3.39,4.28,.008,7)
rod((0,0,.008),(0,0,.38),.453,8,48)
rod((0,0,.38),(0,0,.414),.47,8,48)
place('terrazzo lounge rug and drum',(13.26,10.63,.024))
for i in range(4):
    a=i*math.pi/2+math.pi/4
    x,y=.373*math.cos(a),.373*math.sin(a)
    rod((0,0,-.322),(x,y,-.414),.018,2)
    rod((x,y,-.414),(x,y,-.437),.021,4)
rod((0,0,-.349),(0,0,-.061),.028,2)
rod((0,0,-.083),(0,0,-.07),.154,4)
# Continuous sweep through seat, curved lumbar and back, with padded edges.
rings=[]
for y,z,w,dy,dz in ((.321,-.047,.23,0,.018),(.287,-.041,.281,0,.044),(.193,-.042,.305,0,.046),
                    (-.103,-.045,.301,0,.046),(-.19,-.027,.293,.016,.045),(-.251,.02,.279,.035,.033),
                    (-.288,.103,.262,.05,.016),(-.332,.39,.243,.057,0),(-.354,.541,.259,.057,0),(-.356,.568,.233,.028,0)):
    row=[]
    for k in range(16):
        t=k*math.tau/16
        a,b=math.cos(t),math.sin(t)
        f=math.copysign(abs(a)**.55,a)
        g=math.copysign(abs(b)**.55,b)
        row.append(bm.verts.new((w*f,y+dy*(g+f*f),z+dz*(g+f*f))))
    rings.append(row)
for a,b in zip(rings,rings[1:]):
    for i in range(16):
        bm.faces.new((a[i-1],a[i],b[i],b[i-1]))
bm.faces.new(rings[0])
bm.faces.new(rings[-1][::-1])
shell=set(v for row in rings for v in row)
faces=[f for f in bm.faces if f.verts[0] in shell]
bmesh.ops.recalc_face_normals(bm,faces=faces)
for f in faces:
    f.material_index=9
    f.smooth=True
chair=None
for i in range(4):
    a=i*math.pi/2+math.pi/4
    chair=place('swivel-'+str(i+1),(13.26+1.12*math.cos(a),10.63+1.12*math.sin(a),.469),
                a+math.pi/2,chair,True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
