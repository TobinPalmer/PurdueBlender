"""Life Science Ranges. Apply to 437a354c with -- output.blend."""
import bpy, bmesh, math, sys, hashlib
from pathlib import Path
from mathutils import Matrix, Vector
from math import sin, cos, pi

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='437a354c1a08e16e8073b2101d5657dcdd1f4fa600024a4d3423a5e721543d59'
anchor=bpy.data.objects['Central plant phenotyping conveyor']
mats=[bpy.data.materials[s] for s in ('Bronze frames.002','Weathered zinc','Extruded aluminum',
       'Pine green','Leaf green','Velvet fern.002','Opal glass.002','Stainless.002','Deep teal')]
for name,rgb in [('Carbon',(.027,.026,.025)),('Bottle green',(.023,.113,.049))]:
    mat=bpy.data.materials.new('LSR '+name)
    mat.diffuse_color=(*rgb,1)
    bs=mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value=mat.diffuse_color
    bs.inputs['Roughness'].default_value=.38
    mats.append(mat)
def box(x,y,z,w,d,h,mat):
    m=Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    for v in bmesh.ops.create_cube(bm,size=1,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis=Vector(b)-Vector(a)
    m=Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,segments=10,cap_ends=True,radius1=r,radius2=r,
                                   depth=axis.length,matrix=m)['verts']:
        for f in v.link_faces:
            f.material_index=mat


def place(name,xyz,data=None):
    if data is None:
        data=bpy.data.meshes.new(name)
        for mat in mats:
            data.materials.append(mat)
        bm.to_mesh(data)
        bm.free()
        data.update()
    o=bpy.data.objects.new(name,data)
    anchor.users_collection[0].objects.link(o)
    o.parent=anchor.parent
    o.matrix_world=Matrix.Translation(xyz)
    return o


def lathe(profile,mat):
    rings=[[bm.verts.new((r*cos(i*pi/12),r*sin(i*pi/12),z)) for i in range(24)] for r,z in profile]
    for a,b in zip(rings,rings[1:]):
        for j in range(24):
            bm.faces.new((a[j-1],a[j],b[j],b[j-1])).material_index=mat


# The empty line in Purdue's opening photograph uses black round holders
# with square green inserts. Preserve the loaded half and its sensor portals.
for o in list(bpy.context.scene.objects):
    if not o.name.startswith('Refinement Phenotyping conveyor '):
        continue
    if not o.name.split('conveyor ')[1].startswith(('Carrier','Nursery pot','Compost','Stem','Leaves','Buds')):
        continue
    bm=bmesh.new()
    bm.from_mesh(o.data)
    selected={v for v in bm.verts if (o.matrix_world@v.co).y<30.652}
    assert all((w in selected) for v in selected for edge in v.link_edges for w in edge.verts)
    bmesh.ops.delete(bm,geom=list(selected),context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    if not o.data.vertices:
        bpy.data.objects.remove(o,do_unlink=True)
bm=bmesh.new()
rod((0,0,.002),(0,0,.056),.28,9)
lathe([(.256,.055),(.286,.302),(.294,.309),(.293,.326),(.262,.326),(.233,.056),(.256,.055)],9)
box(0,0,.085,.242,.242,.045,10)
for side in (-1,1):
    for w,z,h in [(.011,.251,.301),(.021,.411,.024)]:
        box(side*.119,0,z,w,.25,h,10)
        box(0,side*.119,z,.227,w,h,10)
data=None
for j in range(12):
    o=place(f'LSR return carrier {j+1:02}',(9.135,19.75+j*.948,1.043),data)
    o['campus_role']='carrier'
    data=o.data
bm=bmesh.new()
for x in (8.76,9.51):
    rod((x,19.59,1.198),(x,40.65,1.198),.019,7)
    for j in range(22):
        box(x,19.75+j*.948,1.13,.038,.05,.14,2)
place('LSR guide rails',(0,0,0))

# Suspended round units and paired fixture runs in the newer high bays.
bm=bmesh.new()
lathe([(.14,0),(.26,.054),(.265,.095),(.212,.105),(.205,.29),(.106,.339),(.088,.349)],9)
rod((0,0,.01),(0,0,.037),.148,0)
rod((0,0,.336),(0,0,.52),.076,1)
for side in (-1,1):
    rod((0,0,.47),(side*.58,0,1.59),.014,7)
for j in range(9):
    rod((-.104+j*.026,.136,.015),(-.104+j*.026,-.136,.015),.004,7)
for j in range(16):
    def loop(i):
        a=i*pi/8
        return (.27+.316*cos(a),0,1.004+.514*sin(a))
    rod(loop(j),loop(j+1),.014,0)
box(0,0,1.617,1.38,.059,.063,2)
data=None
for i in range(5):
    x=-31.435+i*8.73
    for j,y in enumerate((24.08,36.08)):
        o=place(f'LSR suspended humidifier {i+1}.{j+1}',(x,y,4.66),data)
        data=o.data
bm=bmesh.new()
for i in range(5):
    x=-31.435+i*8.73
    for y in (24.08,36.08):
        for d in (-.61,.61):
            rod((x+d,y,6.3),(x+d,y,7.254),.016,2)
    for d in (-.95,.95):
        for j in range(7):
            y=20.73+j*3.1
            box(x+d,y,5.071,.133,2.21,.073,2)
            box(x+d,y,5.025,.112,2.14,.023,6)
            for dy in (-.86,.86):
                rod((x+d,y+dy,5.11),(x+d,y+dy,6.31),.009,0)
        box(x+d,30.03,6.336,.048,22.03,.056,2)
        for y in (20.73,26.93,33.13,39.33):
            rod((x+d,y,6.36),(x+d,y,7.21),.012,2)
place('LSR high bay lighting and supports',(0,0,0))

# Vary leaf silhouettes at the existing stem positions without adding
# individual scene objects for the plants or widening the bench footprint.
for o in list(bpy.context.scene.objects):
    if not (o.name=='Plant stems' or o.name.startswith('Refinement Range ') and ' Stem Pine green' in o.name):
        continue
    bm=bmesh.new()
    vertices=o.data.vertices
    assert len(vertices)%8==0
    for i in range(0,len(vertices),8):
        points=[o.matrix_world@vertices[k].co for k in range(i,i+8)]
        mid=sum(points,Vector())/8
        assert max((p-mid).xy.length for p in points)<.012
        h=max(p.z for p in points)-min(p.z for p in points)
        for j in range(5):
            a=i*.361+j*2.4
            f=Vector((cos(a),sin(a),0))
            s=Vector((-sin(a),cos(a),0))
            z=Vector((0,0,1))
            p=mid+z*h*(.095*j-.35)
            length=.175+.069*sin(a*.72)**2
            vs=[bm.verts.new(v) for v in (p,p+f*length*.46+s*.058+z*.048,
                p+f*length*.56+z*.075,p+f*length*.46-s*.058+z*.048,p+f*length-z*.035)]
            for face in [(0,2,1),(0,3,2),(1,2,4),(2,3,4)]:
                bm.faces.new([vs[k] for k in face]).material_index=3+(j+i)%3
    place(o.name.split(' Stem')[0]+' lower canopy',(0,0,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
