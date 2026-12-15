"""Connect the inferred finished basement under the existing stair at 434 Grant."""
import bpy
import bmesh
import hashlib
import sys
from pathlib import Path
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '443ac8515f5f7bee673576a755db1626c5ba791ae3f24d391575c16f14ab7f9f'
floor = bpy.data.objects['main floor']
wall = bpy.data.objects['stair enclosure']
assert len(floor.data.vertices)==len(wall.data.vertices)==8
bm = bmesh.new()


def block(a,b,mat=0):
    dim = Vector(b)-Vector(a)
    matrix = Matrix.Translation((Vector(a)+Vector(b))/2) @ Matrix.Diagonal((*dim,1))
    verts = bmesh.ops.create_cube(bm,size=1,matrix=matrix)['verts']
    for v in verts:
        for f in v.link_faces:
            f.material_index=mat


def rod(a,b,r,mat):
    axis = Vector(b)-Vector(a)
    matrix = Matrix.Translation((Vector(a)+Vector(b))/2) @ axis.to_track_quat('Z','Y').to_matrix().to_4x4()
    verts = bmesh.ops.create_cone(bm,segments=12,cap_ends=True,radius1=r,radius2=r,
                                 depth=axis.length,matrix=matrix)['verts']
    for v in verts:
        for f in v.link_faces:
            f.material_index=mat


# Keep the existing floor object, material and perimeter.
corners = [floor.matrix_world@v.co for v in floor.data.vertices]
x0,y0,z0 = [min(v[i] for v in corners) for i in range(3)]
x1,y1,z1 = [max(v[i] for v in corners) for i in range(3)]
assert abs(z1-.87)<.002
for a,b,c,d in [(x0,300.22,y0,y1),(301.38,x1,y0,y1),
                (300.22,301.38,y0,152.28),(300.22,301.38,154.99,y1)]:
    block((a,c,z0),(b,d,z1))
bm.transform(floor.matrix_world.inverted())
bm.to_mesh(floor.data)
bm.clear()
# End the west wall at the landing so the lower flight exits to the lounge.
for v in wall.data.vertices:
    p=wall.matrix_world@v.co
    if p.y>155.89:
        p.y=155.09
        v.co=wall.matrix_world.inverted()@p
wall.data.update()


def emit(name,pivot):
    data=bpy.data.meshes.new(name)
    for n in ['Oak','Interior plaster','Walnut','Brushed brass','Opal glass']:
        data.materials.append(bpy.data.materials[n])
    bmesh.ops.translate(bm,verts=list(bm.verts),vec=-Vector(pivot))
    bm.to_mesh(data)
    bm.clear()
    ob=bpy.data.objects.new('Grant • '+name,data)
    floor.users_collection[0].objects.link(ob)
    ob.location=pivot
    return ob


# Fourteen treads and the main floor landing make fifteen rises.
for j in range(14):
    z=-1.77+(j+1)*.176
    y=151.84+j*.225
    block((300.24,y,z-.176),(301.36,y+.225,z),0)
    block((300.24,y-.013,z-.025),(301.36,y,z),2)
block((300.24,154.99,.694),(301.36,155.03,.79),0)
stairs=emit('Basement stair',(300.8,151.84,-1.77))
stairs['riser_count']=15
stairs['rise_m']=.176
stairs['run_m']=.225
for x,sign in [(300.2,1),(301.4,-1)]:
    block((x-.045,151.83,-1.77),(x+.045,155.01,.79),1)
    u=x+sign*.105
    rod((u,151.89,-.69),(u,154.99,1.735),.031,2)
    for j in [0,4,8,12,13]:
        y=151.89+j*.225
        z=-.69+j*.176
        rod((x,y,z-.055),(u,y,z-.055),.014,3)
        rod((u,y,z-.055),(u,y,z),.014,3)
block((300.04,155.09,.87),(300.2,155.14,3.53),2)
block((300.21,154.04,.51),(300.27,154.30,.76),4)
emit('Lower stair lining and rails',(300.8,154,0))
light=bpy.data.lights.new('Lower stair wall lamp','POINT')
light.energy,light.color,light.shadow_soft_size=26,(1,.86,.67),.17
lamp=bpy.data.objects.new('Grant • lower stair lamp',light)
floor.users_collection[0].objects.link(lamp)
lamp.location=(300.33,154.17,.635)
lamp['fixture_group']='moosehead/lower-stair'
# Shorten the rug at the lounge turn. Keep its south edge fixed.
rug=bpy.data.objects['L1 Area rug Woven taupe']
for v in rug.data.vertices:
    p=rug.matrix_world@v.co
    p.y=151.99+(p.y-151.99)*.855
    v.co=rug.matrix_world.inverted()@p
rug.data.update()
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
