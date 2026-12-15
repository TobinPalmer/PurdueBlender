"""Triangle lounge: preserve the summer 2026 furniture, correct the art and ottoman."""
import hashlib
from pathlib import Path
import sys

import bpy
import bmesh
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest() == 'f836ddfb32b56cdd44b1374e6c8da8a8fc4899a6cc71680121ff029a4d7d2742'
asset = bpy.data.collections['Asset_massing_triangle_fraternity_8477ad9']
root = bpy.data.objects['AssetRoot']
floor = next(c for c in bpy.data.collections if c.name.startswith('F1 '))
origin = Vector((-300.005787,-232.465361,0))
u = Vector((.99964265,-.02673146,0))
v = Vector((.02673146,.99964265,0))
for obj in list(asset.all_objects):
    if obj!=root and not obj.parent:
        obj.parent = root
        if obj.name.startswith(('Refinement Lounge','Refinement Triangle Composite','Refinement Triangle Portrait')):
            if obj.name not in floor.objects:
                floor.objects.link(obj)


def part(key):
    return next(o for o in asset.all_objects if o.name.startswith('2026 main lounge') and o.name.endswith('| '+key))


# The final 36-sided ottoman was embedded in the north sectional.
base = part('sofa')
moved = 0
for vertex in base.data.vertices:
    p = base.matrix_world @ vertex.co - origin
    if abs(p.dot(u)-12.3)<.58 and abs(p.dot(v)-6.4)<.56 and min(abs(p.z-h) for h in (1.235,1.685)) < .001:
        vertex.co += .942*u
        moved += 1
assert moved == 72
base.data.update()
for name in ('Ottoman top.002','Welt.002'):
    bpy.data.objects[name].location += .942*u

palette = [part(k).data.materials[0] for k in ('walnut','cream_panel','slate','gold','black','oak','sofa')]
vertices,faces,slots = [],[],[]


def point(x,y,z):
    return u*x+v*y+Vector((0,0,z))


def face(pts,ink):
    start = len(vertices)
    vertices.extend(pts)
    faces.append(tuple(reversed(range(start,len(vertices)))))
    slots.append(ink)


def emit(name,pivot):
    m = bpy.data.meshes.new(name)
    m.from_pydata(vertices,[],faces)
    for polygon,slot in zip(m.polygons,slots):
        polygon.material_index = slot
    m.update()
    for mat in palette:
        m.materials.append(mat)
    ob = bpy.data.objects.new(name,m)
    floor.objects.link(ob)
    ob.parent = root
    ob.location = origin+point(*pivot)
    vertices.clear()
    faces.clear()
    slots.clear()
    return ob


# Paint the room-facing side of the existing walnut frames.
for i,(a,b) in enumerate([(5.25,6.44),(7.13,8.34),(9.,10.1)]):
    width = b-a-.084
    def art(coords,color,layer):
        face([point((x-.5)*width,.003*layer,(z-.5)*1.005) for x,z in coords],color)
    art([(0,0),(1,0),(1,1),(0,1)],1,1)
    if i<2:
        for row in range(2):
            for col in range(2):
                x,z = .5*col,.5*row
                tri = [(x,z),(x+.5,z),(x+.5,z+.5)] if (row+col+i)%2 else [(x,z),(x+.5,z+.5),(x,z+.5)]
                art(tri,2 if row!=col else 5,2)
        art([(.16,.5),(.5,.16),(.84,.5),(.5,.84)],2 if i else 1,3)
        art([(.16,.5),(.5,.5),(.5,.84)],5 if i else 2,4)
    else:
        for x in (.12,.55):
            for z in (.14,.55):
                art([(x,z),(x+.33,z),(x+.33,z+.31),(x,z+.31)],2,2)
                art([(x+.03,z+.03),(x+.30,z+.03),(x+.30,z+.28),(x+.03,z+.28)],5,3)
                art([(x+.04,z+.07),(x+.145,z+.235),(x+.28,z+.07)],1,4)
    ob = emit(f'Triangle | Lounge print {i+1}',((a+b)/2,.466,3.265))
    ob['campus_role'],ob['campus_action'] = 'artwork','inspect'
    ob['campus_id'] = f'triangle/lounge/print-{i+1}'

# The current photo shows a low grey loveseat against the art wall.
# Picture frames, shelf end trim and side cheeks on the log niche.
def block(x,y,z,w,d,h,slot):
    i = len(vertices)
    vertices.extend(point(x+a*w/2,y+b*d/2,z+c*h/2) for c in (-1,1)
                    for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)])
    for f in [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]:
        faces.append(tuple(i+j for j in f))
        slots.append(slot)


for z in (1.35,1.89,2.49,3.09,3.69):
    for j in range(3):
        cy = 3.02+j*.57
        height = .23+.037*(j%2)
        center = z+.047+height/2
        block(.764,cy,center,.026,.185,height,4)
        block(.78,cy,center,.007,.158,height-.024,1)
        block(.785,cy,center,.003,.115,height-.069,2 if j==1 else 5)
        block(.787,cy,center-.017,.002,.064,.044,0)
for y0 in (4.16,4.62):
    block(.637,y0,2.40,.152,.018,2.185,0)
for j in range(5):
    block(.637,4.39,1.396+j*.448,.152,.447,.017,0)
block(.433,8.149,3.116,.045,.896,.941,0)
block(.459,8.149,3.116,.009,.839,.88,1)
block(.466,8.149,3.116,.005,.644,.672,4)
block(.471,8.149,3.116,.005,.574,.60,5)
for j in range(4):
    block(.475,8.149,3.02+j*.049,.003,.34,.013,1)
emit('Triangle | Hearth gallery and log cradle',(0,0,0))
bm = bmesh.new()


def cushion(x,y,z,w,d,h,slot,r):
    pts = bmesh.ops.create_cube(bm,size=1)['verts']
    for p in pts:
        p.co = point(x+w*p.co.x,y+d*p.co.y,z+h*p.co.z)
        for f in p.link_faces:
            f.material_index = slot
    bm.normal_update()
    edges = {e for p in pts for e in p.link_edges}
    bmesh.ops.bevel(bm,geom=pts+list(edges),offset=r,profile=.5,segments=3,affect='EDGES',material=slot)


cushion(0,0,-.215,2.12,.82,.206,2,.049)
for side in (-1,1):
    cushion(.464*side,.07,-.071,.913,.67,.15,2,.064)
    cushion(.464*side,-.298,.204,.917,.222,.606,2,.082)
    cushion(1.005*side,0,.004,.19,.818,.541,2,.076)
    for dy in [-.318,.318]:
        cushion(.943*side,dy,-.399,.069,.068,.163,0,.01)
mesh = bpy.data.meshes.new('Triangle | Grey loveseat')
for mat in palette:
    mesh.materials.append(mat)
bm.to_mesh(mesh)
bm.free()
mesh.update()
seat = bpy.data.objects.new('Triangle | South wall loveseat',mesh)
floor.objects.link(seat)
seat.parent = root
seat.location = origin+point(6.96,1.009,1.70)
seat['campus_id'] = 'triangle/lounge/loveseat'
seat['campus_role'],seat['campus_action'] = 'seat','sit'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
