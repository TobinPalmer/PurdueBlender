"""Beta Phi's two-sided foyer screen and billiards room, Candlelight Fall 2014."""
import hashlib
import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    '2b7ea1bad604eda35ae7c04ba92ce521a8e045aef97e8fe1ec1c87f5d89fbcb0'
)
lib=runpy.run_path('audit/massing_house_301841252_e4f8f05/second_pass/scripts/pike_config.py')
arch=bpy.data.objects['PKA_Interior_F1_Arch']
col=arch.users_collection[0]
floor=arch.data
stone=floor.materials.find('PKA_Foyer_Marble')
oak=floor.materials.find('PKA_Oak_Floor')
assert min(stone,oak)>=0
faces=[p for p in floor.polygons if p.material_index==stone]
assert len(faces)==12
for p in faces:
    p.material_index=oak
floor.update()

names=['Mahogany','Oak_Furn','Whiteboard','Brass','Glass_Frosted','Warm_Glow','Crest_Shield',
       'Linen_White','Walnut','Wrought_Iron','Fabric_Garnet','Book_Navy','Book_Green','Fabric_Gold']
mats=[bpy.data.materials['PKA_'+n] for n in names]
def finish(name):
    return lib['finish_mesh'](bm,'PKA '+name,mats,col,arch.parent)


def box(*args):
    lib['bm_box'](bm,*args)


def cylinder(x,y,z0,z1,r,m):
    lib['bm_cyl'](bm,x,y,z0,z1,r,r,24,m)


def shield(c,u,v):
    q=Vector(c)
    lib['bm_uv_quad'](bm,q-u-v,q+u-v,q+u+v,q-u+v,6,bm.loops.layers.uv.verify())


# The center screen has a crest facing the entrance, a marker board facing
# the stairs and a textured upper light. Position inferred from circulation.
bm=bmesh.new()
x,y=-277.77,403.63
def panel(a,b,c,d,z0,z1,m):
    box(x+a,x+b,y+c,y+d,z0,z1,m)


panel(-.055,.055,-1.36,1.36,.45,1.51,0)
panel(-.032,.032,-1.36,1.36,1.51,2.84,7)
panel(-.042,-.032,-1.36,1.36,1.51,2.84,7)
lib['bm_uv_quad'](bm,(x-.043,y+1.30,1.54),(x-.043,y-1.30,1.54),
                  (x-.043,y-1.30,2.79),(x-.043,y+1.30,2.79),2,bm.loops.layers.uv.verify())
for side in (-1,1):
    a=1.38*side
    panel(-.09,.09,a-.069,a+.069,.45,3.45,0)
    panel(-.112,.112,a-.09,a+.09,3.22,3.28,8)
    for a in (-.46,.46):
        panel(min(.055*side,.079*side),max(.055*side,.079*side),a-.048,a+.048,.55,1.4,0)
    for a in (-.91,0,.91):
        panel(min(.055*side,.063*side),max(.055*side,.063*side),a-.39,a+.39,.61,1.34,8)
for z0,z1 in [(.45,.57),(1.4,1.54),(2.79,2.93),(3.28,3.45)]:
    panel(-.092,.092,-1.45,1.45,z0,z1,0)
panel(-.018,.018,-1.317,1.317,2.93,3.28,4)
panel(-.168,-.09,-1.26,1.26,1.42,1.455,8)
for i,m in enumerate((9,10,11)):
    a=-.92+i*.22
    panel(-.142,-.124,a,a+.176,1.455,1.473,m)
    panel(-.142,-.124,a,a+.036,1.473,1.478,7)
# Cream disk with the library's existing chapter shield.
ring=bmesh.ops.create_cone(bm,segments=48,radius1=.55,radius2=.55,depth=.011,
    cap_ends=True,matrix=Matrix.Translation((x+.040,y,2.156)) @ Matrix.Rotation(math.pi/2,4,'Y'))
for v in ring['verts']:
    for f in v.link_faces:
        f.material_index=7
shield((x+.047,y,2.156),Vector((0,.324,0)),Vector((0,0,.39)))
for a in (-.90,0,.90):
    cylinder(x-.018,y+a,3.222,3.28,.061,3)
    cylinder(x-.018,y+a,3.214,3.222,.048,5)
finish('Beta Phi message divider')

# The hall photograph shows a lit case with lower doors, glazed shelves,
# wood mullions and mixed plaques and cups. Keep the rear passage clear.
bm=bmesh.new()
x,y=-280.20,399.32
glass=bpy.data.materials.new('PKA display glass')
if not glass.use_nodes:
    glass.use_nodes=True
nodes=glass.node_tree.nodes
shader=nodes.get('Principled BSDF')
shader.inputs['Alpha'].default_value=.032
shader.inputs['Roughness'].default_value=.14
mats.append(glass)
panel(-.46,0,0,2.12,.45,1.21,0)
panel(-.46,0,0,2.12,2.96,3.06,0)
panel(-.03,0,0,2.12,1.21,2.96,7)
for i in range(4):
    a=i*.69+.025
    panel(-.465,0,a-.025,a+.025,1.21,2.96,8)
for i in range(3):
    c=i*.69+.37
    panel(-.485,-.46,c-.32,c+.32,.53,1.15,1)
    panel(-.498,-.485,c-.29,c+.29,.57,1.11,0)
    panel(-.514,-.498,c+.19,c+.27,.97,1.0,3)
    panel(-.454,-.45,c-.32,c+.32,1.21,2.96,14)
    panel(-.422,-.05,c-.32,c+.32,1.94,1.955,14)
    panel(-.34,-.19,c-.25,c+.25,2.944,2.96,5)
    for j,z in enumerate((1.21,1.955)):
        h=(.40,.55,.46)[(i+j)%3]+.10*j
        if (i+j)%3==2:
            panel(-.27,-.19,c-.22,c+.22,z,z+h,8)
            panel(-.282,-.27,c-.18,c+.18,z+.055,z+h-.055,3)
            panel(-.287,-.282,c-.155,c+.155,z+.083,z+h-.083,9)
            for k in range(4):
                panel(-.29,-.287,c-.11,c+.11,z+.15+k*.055,z+.16+k*.055,3)
        else:
            panel(-.343,-.109,c-.124,c+.124,z,z+.094,8)
            panel(-.35,-.343,c-.09,c+.09,z+.018,z+.076,3)
            for za,zb,r0,r1 in [(.094,.128,.087,.041),(.128,h-.18,.025,.023),
                                (h-.18,h-.136,.036,.079),(h-.136,h,.079,.14)]:
                lib['bm_cyl'](bm,x-.229,y+c,z+za,z+zb,r0,r1,18,3)
            cylinder(x-.229,y+c,z+h,z+h+.005,.125,8)
            for side in (-1,1):
                for k in range(7):
                    a=k*math.pi/6
                    cylinder(x-.229,y+c+side*(.105+.059*math.sin(a)),
                             z+h-.082+.058*math.cos(a)-.017,z+h-.082+.058*math.cos(a)+.017,.013,3)
finish('Beta Phi trophy gallery')
for i in range(3):
    lib['add_area_light'](f'PKA case strip {i+1}',(x-.38,y+.37+.69*i,2.925),
                          .09,.47,12,col,arch.parent,color=(1,.81,.54))

# Clear the obsolete chandelier in front of the transom.
furn=bpy.data.objects['PKA_Interior_F1_Furn']
bm=bmesh.new()
bm.from_mesh(furn.data)
drop={f for f in bm.faces if all(abs(v.co.x+276.60)<.51 and abs(v.co.y-403.65)<.52
                                 and v.co.z>2.80 for v in f.verts)}
assert len(drop)>100 and all(g in drop for f in drop for v in f.verts for g in v.link_faces)
bmesh.ops.delete(bm,geom=list(drop),context='FACES')
bm.to_mesh(furn.data)
bm.free()
bm=bmesh.new()
for a in (-276.6,-278.7):
    for b in (401.58,403.65,405.72):
        cylinder(a,b,3.432,3.45,.092,7)
        cylinder(a,b,3.426,3.432,.08,5)
finish('Foyer downlights')

# The pool photo shows downlights, a central emblem and dark pocket cups.
# Keep the mahogany frame. Replace solid brass plugs, block cue, cylinder
# balls and unsupported hanging shades.
furn=bpy.data.objects['PKA_Interior_Upper_Furn']
bm=bmesh.new()
bm.from_mesh(furn.data)
discard=set()
cx,cy=-277.3,420.3
for f in bm.faces:
    a,b,z=f.calc_center_median()
    a-=cx
    b-=cy
    if abs(a)>1.3 or abs(b)>.74:
        continue
    mat=furn.data.materials[f.material_index].name
    if 5.54<z<5.78 and mat in ('PKA_Brass','PKA_Emerald_Lamp'):
        discard.add(f)
    elif 4.449<z<4.52 and mat in ('PKA_Brass','PKA_Linen_White','PKA_Mahogany'):
        if mat!='PKA_Mahogany' or (abs(b)<.16 and .3<a<.6):
            discard.add(f)
assert all(g in discard for f in discard for v in f.verts for g in v.link_faces)
assert len(discard)>160
bmesh.ops.delete(bm,geom=list(discard),context='FACES')
bm.to_mesh(furn.data)
bm.free()
furn.data.update()
bm=bmesh.new()
for a in (-1.22,0,1.22):
    for b in (-.66,.66):
        cylinder(cx+a,cy+b,4.49,4.498,.058,8)
        cylinder(cx+a,cy+b,4.498,4.50,.047,9)
for a in (-1.28,0,1.28):
    for b in (-1.15,1.15):
        cylinder(cx+a,cy+b,6.429,6.447,.105,7)
        cylinder(cx+a,cy+b,6.423,6.429,.081,5)
shield((cx,cy,4.456),Vector((.188,0,0)),Vector((0,.232,0)))
# Dark frieze and short raised blinds above the table in the chapter photo.
for z0,z1,d,m in [(6.16,6.40,.038,0),(6.135,6.165,.06,8),(6.4,6.45,.07,8)]:
    box(-285.45,-274.52,424.56-d,424.56,z0,z1,m)
    box(-274.52-d,-274.52,415.71,424.56-d,z0,z1,m)
    box(-285.45,-274.52-d,415.70,415.70+d,z0,z1,m)
    box(-285.46,-285.46+d,415.71+d,424.56-d,z0,z1,m)
for yc in (418.15,422.4):
    box(-274.62,-274.535,yc-.59,yc+.59,6.06,6.13,8)
    for i in range(12):
        z=6.03-i*.032
        box(-274.606,-274.554,yc-.53,yc+.53,z,z+.009,0)
    for side in (-.415,.415):
        cylinder(-274.576,yc+side,5.671,6.061,.003,9)
for xc in (-277.5,-282.4):
    box(xc-.59,xc+.59,424.46,424.54,6.06,6.13,8)
    for i in range(7):
        z=6.03-i*.032
        box(xc-.53,xc+.53,424.476,424.524,z,z+.009,0)
    for side in (-.415,.415):
        cylinder(xc+side,424.502,5.838,6.061,.003,9)
for sx in (-1,1):
    for sy in (-1,1):
        u,v=cx+sx*1.10,cy+sy*.56
        box(u-.103,u+.103,v-.103,v+.103,3.65,4.29,0)
        box(u-.11,u+.11,v-.11,v+.11,3.65,3.69,8)
        box(u-.118,u+.118,v-.118,v+.118,4.21,4.29,8)
for a in (-.925,-.61,-.305,.305,.61,.925):
    for v in (cy-.67,cy+.67):
        cylinder(cx+a,v,4.49,4.492,.008,7)
finish('Billiards crest pockets and downlights')
for i,(a,b,m) in enumerate([(-.54,0,7),(.38,0,13),(.433,-.03,10),(.433,.03,11),
                             (.486,-.06,12),(.486,0,9),(.486,.06,7)]):
    bm=bmesh.new()
    bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=.0285)
    for f in bm.faces:
        f.material_index=m
        f.smooth=True
    ball=finish(f'Billiard ball {i:02}')
    ball.location=(cx+a,cy+b,4.4835)
    ball['campus_role']='billiard_ball'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
