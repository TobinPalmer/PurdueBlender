"""Glenwood parlor, aligned with the r03 local frame."""
import math
import sys
import hashlib
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == '93d339b3f719ede004a5a1fafbe2fb0777ee4560f84ea5cc9611f2cb91ca5e56'
col = next(c for c in bpy.context.scene.collection.children if c.name.startswith('Asset_'))
frame = Matrix.Translation((-286.71,226.26,0)) @ Matrix.Rotation(math.radians(-1.65),4,'Z')
bm = bmesh.new()
white, bronze, black, oak, honey, linen, glass = range(7)
mats = [bpy.data.materials[n] for n in ['R02 painted white trim','Brushed brass','R02 black shutters and rail',
                                      'Oak','R02 honey oak','Ivory linen','Window glass']]
pane = mats[glass].copy()
pane.name = 'Glenwood • clear sunroom glazing'
pane.use_nodes = True
nodes = pane.node_tree.nodes
nodes.clear()
output = nodes.new('ShaderNodeOutputMaterial')
trans = nodes.new('ShaderNodeBsdfTransparent')
trans.inputs[0].default_value = (.90,.944,.95,1)
pane.node_tree.links.new(trans.outputs[0],output.inputs[0])
mats[glass] = pane


def put(name,data,p):
    ob = bpy.data.objects.new('Glenwood • '+name,data)
    col.objects.link(ob)
    ob.matrix_world = frame @ Matrix.Translation(p)
    return ob


def emit(name,p):
    mesh = bpy.data.meshes.new(name)
    for mat in mats:
        mesh.materials.append(mat)
    bmesh.ops.translate(bm,verts=list(bm.verts),vec=-Vector(p))
    bm.to_mesh(mesh)
    bm.clear()
    return put(name,mesh,p)


def paint(part,mat):
    for v in part['verts']:
        for f in v.link_faces:
            f.material_index = mat


def box(x,y,z,w,d,h,mat):
    matrix = Matrix.Translation((x,y,z)) @ Matrix.Diagonal((w,d,h,1))
    paint(bmesh.ops.create_cube(bm,size=1,matrix=matrix),mat)


def rod(a,b,r,mat,top=None):
    delta = Vector(b)-Vector(a)
    matrix = Matrix.Translation((Vector(a)+Vector(b))/2) @ delta.to_track_quat('Z','Y').to_matrix().to_4x4()
    paint(bmesh.ops.create_cone(bm,segments=20,cap_ends=True,radius1=r,radius2=top or r,
                                depth=delta.length,matrix=matrix),mat)


# Original slabs are opaque even across the pane fields.
old = [o for o in col.all_objects if o.name.startswith('French door')]
assert len(old)==32
for ob in old:
    bpy.data.objects.remove(ob,do_unlink=True)
for y,side,label in [(-2.187,-1,'south'),(1.963,1,'north')]:
    for s in [-1,1]:
        box(12.79,y+s*.502,1.703,.093,.082,2.166,white)
    box(12.79,y,2.749,.093,1.086,.093,white)
    emit(label+' sunroom casing',(12.79,y,.62))
    for s in [-1,1]:
        box(12.84,y+s*.418,1.661,.057,.068,2.058,white)
        box(12.84,y+s*.128,1.702,.045,.027,1.798,white)
    box(12.84,y,.717,.057,.768,.17,white)
    box(12.84,y,2.645,.057,.768,.09,white)
    for j in range(1,5):
        box(12.84,y,.802+j*.3596,.044,.768,.028,white)
    box(12.84,y,1.701,.006,.766,1.796,glass)
    for s in [-1,1]:
        x = 12.84+s*.065
        rod((12.84,y-side*.415,1.59),(x,y-side*.415,1.59),.019,bronze)
        rod((x,y-side*.415,1.59),(x,y-side*.30,1.59),.015,bronze)
    door = emit(label+' French door',(12.87,y+side*.452,.632))
    door['campus_id'] = 'glenwood/parlor/'+label
    door['campus_action'],door['campus_role'] = 'swing','door'
    door['campus_axis'],door['campus_open_deg'] = 'Z',90.0*side

# The house photograph shows a plank dial with four large numerals.
for name in ['Clock','Clock.001','L1 Hour Walnut','Hands','Hands.001']:
    bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
cy,cz = -.097,2.681
for i in range(10):
    y0 = -.51+i*.102+.001
    y1 = y0+.1
    pts = []
    for sign in [1,-1]:
        for k in range(9):
            y = y0+(y1-y0)*(k if sign>0 else 8-k)/8
            pts.append((cy+y,cz+sign*math.sqrt(.51**2-y**2)))
    rings = [[bm.verts.new((x,y,z)) for y,z in pts] for x in (12.452,12.521)]
    faces = [bm.faces.new(rings[0]),bm.faces.new(rings[1][::-1])]
    for k in range(len(pts)):
        faces.append(bm.faces.new([rings[0][k-1],rings[1][k-1],rings[1][k],rings[0][k]]))
    for face in faces:
        face.material_index = [oak,honey,honey,oak,honey][i%5]
rod((12.39,cy,cz),(12.452,cy,cz),.029,bronze)
for dy,dz in [(-.219,.186),(.026,.365)]:
    rod((12.411,cy,cz),(12.411,cy+dy,cz+dz),.011,black)
emit('Plank dial and hands',(12.45,cy,cz))
for n in [12,3,6,9]:
    data = bpy.data.curves.new('Clock numeral','FONT')
    data.body,data.align_x,data.align_y = str(n),'CENTER','CENTER'
    data.size,data.extrude,data.offset = .309,.011,.005
    data.materials.append(mats[black])
    t = n*math.pi/6
    ob = put('Dial '+str(n),data,(12.45,cy-.365*math.sin(t),cz+.365*math.cos(t)))
    ob.matrix_world = ob.matrix_world @ Matrix.Rotation(-math.pi/2,4,'Z') @ Matrix.Rotation(math.pi/2,4,'X')
# Single pale candlestick and dark lantern flank the dial.
for z,h,r,t in [(2.14,.035,.084,.084),(2.175,.062,.07,.029),(2.237,.245,.028,.022),(2.482,.058,.024,.074),(2.54,.02,.078,.078)]:
    rod((12.381,.609,z),(12.381,.609,z+h),r,white,t)
for z in [2.156,2.403]:
    box(12.389,-.808,z,.174,.174,.03,black)
for dx in [-.075,.075]:
    for dy in [-.075,.075]:
        a,b = 12.389+dx,-.808+dy
        rod((a,b,2.16),(a,b,2.4),.008,black)
        rod((a,b,2.4),(12.389,-.808,2.5),.009,black)
rod((12.389,-.808,2.175),(12.389,-.808,2.321),.044,linen)
box(12.481,cy,3.229,.096,1.87,.09,white)
emit('Mantel accessories and cornice',(12.38,cy,2.14))
# Move both sofas and their matching cushions back from the two doorways.
for name in ['L1 Upholstery Slate upholstery','L1 Upholstery Velvet fern']:
    ob = bpy.data.objects[name]
    local = frame.inverted() @ ob.matrix_world
    chosen = {v.index for v in ob.data.vertices if (local @ v.co).x > 9}
    assert chosen and all((e.vertices[0] in chosen)==(e.vertices[1] in chosen) for e in ob.data.edges)
    for i in chosen:
        v = ob.data.vertices[i]
        v.co = local.inverted() @ (local @ v.co - Vector((.51,0,0)))
bpy.data.objects['L1 Hearth rug Woven taupe'].location += frame.to_3x3() @ Vector((-.51,0,0))
# The archival balustrade has a dark vertical rhythm below its wood rail.
bpy.data.objects['Refinement Foyer Spindle Painted warm white.001'].data.materials[0] = bpy.data.materials['R02 dark walnut']
# Recess the light source inside the existing parlor pendant.
light = bpy.data.lights.new('Glenwood parlor lamp','POINT')
light.energy,light.color,light.shadow_soft_size = 64,(1,.88,.74),.26
put('Parlor light',light,(10.7,0,2.81))['fixture_group']='glenwood/parlor'
bm.free()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
