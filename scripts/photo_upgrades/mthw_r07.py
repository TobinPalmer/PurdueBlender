"""Matthews 210 teaching position and lecture capture. Run after matthews_210.py."""
import hashlib
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

base=Path(bpy.data.filepath)
out=Path(sys.argv[-1]).resolve()
assert base!=out and hashlib.sha256(base.read_bytes()).hexdigest()=='a21043525c76141077265a7498aab8d5c2c20f6ebe094f69bc89eca8d1bbf9d8'
basis=Matrix(((.99993,-.00541,0),(.01169,.99999,0),(0,0,1)))
origin=Vector((-239.0447,-331.6559,0))
collection=bpy.data.collections['Matthews F2']
palette=[bpy.data.materials[m] for m in ('Bronze frames','Satin aluminum','Walnut','MTHW Interior oak','Lounge navy','Ivory linen','Brushed brass')]


def box(x,y,z,w,d,h,material):
    for v in bmesh.ops.create_cube(bm,size=1)['verts']:
        v.co=Vector((x+w*v.co.x,y+d*v.co.y,z+h*v.co.z))
        for face in v.link_faces:
            face.material_index=material


def tube(a,b,r,material):
    a,b=Vector(a),Vector(b)
    m=Matrix.Translation((a+b)/2)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4()
    for v in bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=r,radius2=r,depth=(b-a).length,matrix=m)['verts']:
        for face in v.link_faces:
            face.material_index=material


def install(name,at,key):
    mesh=bpy.data.meshes.new(name)
    for material in palette:
        mesh.materials.append(material)
    bm.to_mesh(mesh)
    bm.free()
    mesh.transform(basis.to_4x4())
    mesh.update()
    obj=bpy.data.objects.new('MTHW 210 '+name,mesh)
    collection.objects.link(obj)
    obj.parent=bpy.data.objects['AssetRoot']
    obj.location=origin+basis@Vector(at)
    obj['campus_id']='mthw/210/'+key
    obj['campus_action'],obj['campus_role']='inspect','equipment'


# Retain the original writing surface and frame. The existing monitor body
# begins 58 mm above the oak top. Stand and presenter controls face north.
bm=bmesh.new()
box(-.06,.054,.009,.236,.132,.018,0)
box(-.06,.056,.043,.044,.036,.056,1)
box(-.06,.117,.203,.338,.009,.266,0)
box(-.06,.123,.203,.313,.005,.237,4)
box(-.06,.129,.256,.233,.004,.006,6)
for i in range(4):
    box(-.155+.062*i,.129,.187,.049,.004,.042,1)
box(-.04,.20,.009,.36,.126,.018,0)
for j in range(4):
    for k in range(13):
        box(-.193+.025*k,.161+.025*j,.020,.021,.02,.005,1)
box(.216,.207,.013,.056,.089,.026,0)
tube((-.43,.055,0),(-.43,.055,.026),.047,0)
tube((-.43,.055,.026),(-.43,.055,.219),.008,1)
tube((-.43,.055,.219),(-.322,.177,.31),.008,0)
tube((-.322,.177,.31),(-.286,.218,.34),.018,0)
box(.058,-.226,-.3335,.85,.027,.603,2)
for i in range(12):
    box(-.32+.069*i,-.245,-.334,.024,.014,.546,3)
box(.32,0,-.376,.224,.41,.688,0)
box(.32,0,-.736,.196,.37,.032,1)
for j in range(6):
    z=-.56+.086*j
    box(.32,.211,z,.211,.016,.074,1)
    box(.32,.222,z,.19,.008,.057,0)
    box(.391,.227,z,.017,.004,.012,6)
install('Instructor controls',(15.312,72.366,5.962),'controls')

# Capture is documented. Model and mounting location are reconstructions.
bm=bmesh.new()
box(0,0,0,.208,.04,.185,1)
box(0,.127,-.08,.202,.253,.028,1)
tube((0,.157,-.067),(0,.157,-.014),.09,0)
for side in (-1,1):
    box(side*.077,.154,.03,.022,.076,.121,0)
tube((-.068,.151,.065),(.068,.151,.065),.066,1)
tube((0,.193,.065),(0,.247,.065),.051,0)
tube((0,.246,.065),(0,.252,.065),.039,4)
install('Lecture camera',(12.49,59.538,7.43),'capture')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
