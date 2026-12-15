"""Smith Student Success Studio, following the three views in S23."""
import hashlib, math, sys
from pathlib import Path
import bmesh, bpy
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()=='863df1f3301f5ebedbd8bc70379bfa89012b958a8a734a3cd7ad2f6e0c0a4337'
fabric=bpy.data.objects['SMTH studio • Window reveals and blinds']
floor=fabric.users_collection[0]
palette=list(fabric.data.materials)
def shape(bm,pos,dims,mat,rounding=0,angle=0,oval=False):
    orient=Matrix.Translation(pos)@Matrix.Rotation(angle,4,'Y')
    if oval:
        verts=bmesh.ops.create_uvsphere(bm,u_segments=12,v_segments=6,radius=.5,
                   matrix=orient@Matrix.Diagonal((*dims,1)))['verts']
    else:
        verts=bmesh.ops.create_cube(bm,size=1,matrix=orient@Matrix.Diagonal((*dims,1)))['verts']
    for v in verts:
        for f in v.link_faces:
            f.material_index=mat
    if rounding:
        bm.normal_update()
        edges={e for v in verts for e in v.link_edges}
        bmesh.ops.bevel(bm,geom=list(edges)+list(verts),offset=rounding,segments=3,
                        profile=.5,affect='EDGES',material=mat)


def studio_mesh(bm,name):
    data=bpy.data.meshes.new('SMTH studio • '+name)
    for mat in palette:
        data.materials.append(mat)
    bm.to_mesh(data)
    bm.free()
    return data


def studio_obj(name,data,pos,yaw=0):
    ob=bpy.data.objects.new('SMTH studio • '+name,data)
    floor.objects.link(ob)
    ob.parent=fabric.parent
    ob.location=pos
    ob.rotation_euler.z=yaw
    return ob


# Retain the portion of the southern cabinet beyond the partition.
bm=bmesh.new()
for name,start in [('Lab blue',176),('Slate',344)]:
    ob=bpy.data.objects[name]
    bm.from_mesh(ob.data)
    vs=list(bm.verts)
    assert all(-415.23<(ob.matrix_world@v.co).y<-412.77 for v in vs[start:start+8])
    for v in vs[start+8:start+16]:
        p=ob.matrix_world@v.co
        if p.y>-418.9:
            p.y=-418.99
            v.co=ob.matrix_world.inverted()@p
    bmesh.ops.delete(bm,geom=vs[start:start+8],context='VERTS')
    bm.to_mesh(ob.data)
    bm.clear()

# Remove wooden slats only. Keep the trim and yellow infill at both sills.
bm.from_mesh(fabric.data)
vs=list(bm.verts)
remove=[]
for i in range(0,len(vs),8):
    group=vs[i:i+8]
    if all(-.076<v.co.x<-.031 and 1.88<v.co.z<3.1 for v in group):
        remove.extend(group)
assert len(remove)==34*8
bmesh.ops.delete(bm,geom=remove,context='VERTS')
bm.to_mesh(fabric.data)
bm.free()

# Paired cast sections, two headers, feet, valve and riser.
bm=bmesh.new()
for i in range(22):
    y=(i-10.5)*.062
    for x in (-.041,.041):
        shape(bm,(x,y,1.293),(.054,.041,.47),2,.012)
    for z in (1.092,1.495):
        shape(bm,(0,y,z),(.122,.04,.062),2,.01)
for z in (1.092,1.495):
    shape(bm,(0,0,z),(.042,1.43,.042),2)
for d in (-1,1):
    shape(bm,(0,d*.581,1.01),(.117,.058,.12),2)
shape(bm,(0,.709,1.23),(.036,.036,.56),2)
shape(bm,(0,.709,1.522),(.055,.055,.033),5)
radiator=studio_mesh(bm,'cast sections')
bm=bmesh.new()
shape(bm,(0,0,4.12),(.047,1.99,.045),5)
for sign in [-1,1]:
    shape(bm,(.087,.922*sign,4.12),(.175,.038,.038),5)
    for j in range(7):
        y=sign*(.557+j*.054)
        x=.026*math.cos(math.pi*j)
        shape(bm,(x,y,2.949),(.056,.055,2.31),5 if j%2 else 7)
        for k in range(18):
            z=1.88+.124*k+.05*(j%2)
            shape(bm,(x-.029,y,z),(.003,.038,.056),4,angle=0,oval=True)
curtains=studio_mesh(bm,'patterned side curtains')
for i,y in enumerate([-416,-413],1):
    studio_obj(f'Radiator {i}',radiator,(-234.134,y,0))
    studio_obj(f'Curtains {i}',curtains,(-234.133,y,0))

# Suspended fixture channels and louvres around the four existing luminous strips.
bm=bmesh.new()
for x in [-235,-239]:
    for y in [-415,-417.5]:
        shape(bm,(x,y,4.283),(1.86,.194,.046),4)
        for d in [-1,1]:
            shape(bm,(x,y+.087*d,4.218),(1.86,.017,.086),4)
            shape(bm,(x+.69*d,y,4.858),(.012,.012,1.104),5)
        for k in range(23):
            shape(bm,(x-.88+k*.08,y,4.176),(.008,.159,.008),4)
studio_obj('Suspension and louvres',studio_mesh(bm,'suspension'),(0,0,0))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
