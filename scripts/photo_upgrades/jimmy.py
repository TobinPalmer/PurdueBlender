"""Store 9006 front entry and cafe chairs. Run on e6fd8ccb with -- output.blend."""
import bpy,bmesh,sys,hashlib,math
from pathlib import Path
from mathutils import Matrix,Vector
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='e6fd8ccb12cbfe3f871e3a792e07fc8d4c4550b5f81b1b67d76a34ddaaa346f5'
frame=Matrix.Translation((449.5501,-401.1609,0))@Matrix.Rotation(math.radians(-10.3147),4,'Z')
anchor=bpy.data.objects['JJ_Interior_Dining_Booths_Signs']
chairs=[(tx+.76*math.sin(a),4.95-.76*math.cos(a),a) for tx in (-1.95,1.45) for a in (0,math.pi/2,math.pi,3*math.pi/2)]
def remove(obj,selector):
    local=frame.inverted()@obj.matrix_world
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        v.tag=selector(*(local@v.co))
    assert all(len({v.tag for v in f.verts})==1 for f in bm.faces)
    dead=[v for v in bm.verts if v.tag]
    print(obj.name,len(dead))
    bmesh.ops.delete(bm,geom=dead,context='VERTS')
    bm.to_mesh(obj.data)
    bm.free()
    return len(dead)
assert remove(bpy.data.objects['JJ_Exterior_Glazing_Frames'],lambda x,y,z:abs(x)<.895 and 8.23<y<8.46 and .079<z<2.33)==112
assert remove(anchor,lambda x,y,z:z<.96 and any(abs(x-u)<.251 and abs(y-v)<.251 for u,v,a in chairs))>400

mats=[bpy.data.materials['JJ_'+s] for s in ('Matte_Black_Steel','Walnut_Wood','Clear_Aluminum','Stainless_Steel','Glass_Storefront')]
bm=bmesh.new()
def place(label,xyz,angle=0,mesh=None,swing=0):
    global bm
    if mesh is None:
        mesh=bpy.data.meshes.new('JJ '+label)
        for m in mats:mesh.materials.append(m)
        bm.to_mesh(mesh)
        bm.free()
        bm=bmesh.new()
    o=bpy.data.objects.new('JJ '+label,mesh)
    o.parent=anchor.parent
    anchor.users_collection[0].objects.link(o)
    o.matrix_world=frame@Matrix.Translation(xyz)@Matrix.Rotation(angle,4,'Z')
    o['campus_id']='jj9006/'+label
    if swing:
        o['campus_role'],o['campus_action']='door','swing'
        o['campus_axis'],o['campus_open_deg']='Z',swing
    else:
        o['campus_role'],o['campus_action']='seat','sit'
        mod=o.modifiers.new('Soft edges','BEVEL')
        mod.width=.004
        mod.segments=3
    return mesh

def paint(verts,m):
    for v in verts:
        for f in v.link_faces:f.material_index=m

def box(x,y,z,w,d,h,m=0):
    mat=Matrix.Translation((x,y,z))@Matrix.Diagonal((w,d,h,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=mat)['verts'],m)
def rod(a,b,r,m):
    v=Vector(b)-Vector(a)
    mat=Matrix.Translation((Vector(a)+Vector(b))/2)@v.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=14,cap_ends=True,radius1=r,radius2=r,depth=v.length,matrix=mat)['verts'],m)

# The meeting stiles carry opposing rounded pulls, with mounting returns on
# each side of the glazing. Each door has its own outboard hinge origin.
for side,label in ((1,'west'),(-1,'east')):
    for z,h in ((.13,.26),(2.19,.10)):
        box(side*.44,-.04,z,.88,.08,h,2)
    for x in (.045,.835):
        box(side*x,-.04,1.20,.09,.08,1.88,2)
    box(side*.44,-.04,1.20,.70,.02,1.88,4)
    for z in (.874,1.129):
        rod((side*.825,0,z),(side*.825,.072,z),.015,3)
    rod((side*.825,.072,.874),(side*.825,.072,1.129),.015,3)
    for x in (.045,.835):
        box(side*x,-.119,.954,.047,.078,.046,3)
    rod((side*.045,-.155,.954),(side*.835,-.155,.954),.021,3)
    place('entry-'+label,(-side*.89,8.38,.08),swing=90*side)

# The dining photograph shows slim black ladder backs, slim wood seats and
# a rear leg continuous to the top rail. Origin is the seat surface.
box(0,.007,-.016,.414,.407,.032,1)
for side in (-1,1):
    box(side*.191,-.201,-.035,.026,.026,.906)
    box(side*.191,.182,-.26,.026,.026,.456)
    box(side*.191,-.0095,-.072,.024,.357,.08)
    box(side*.191,-.0095,-.304,.022,.357,.022)
    box(0,side*.178,-.072,.356,.024,.08)
for z in (.105,.195,.285,.375):
    box(0,-.201,z,.356,.022,.048)
box(0,-.201,-.266,.356,.022,.023)
mesh=None
for i,(x,y,a) in enumerate(chairs):
    mesh=place('cafe-'+str(i+1),(x,y,.558),a,mesh)
# Bridge the gap between the tile edge at 8.176 and the patio at 8.47.
# A 15 mm rise over 294 mm keeps both leaves above the finished surface.
slab=bpy.data.objects['JJ_Interior_Floors_Ceilings']
bm.from_mesh(slab.data)
bm.verts.ensure_lookup_table()
al=bpy.data.materials['JJ_Clear_Aluminum']
slab.data.materials.append(al)
xf=slab.matrix_world.inverted()@frame
verts=bmesh.ops.create_cube(bm,size=1)['verts']
paint(verts,len(slab.data.materials)-1)
for v in verts:
    x,y,z=v.co
    v.co=xf@Vector((x*1.794,8.323+y*.294,(.0675+.015*y) if z>0 else 0))
bm.to_mesh(slab.data)
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
