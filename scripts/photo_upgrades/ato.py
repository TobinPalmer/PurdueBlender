"""Maltese Manor stair repair, using the NRHP foyer and stair photographs."""
import hashlib
import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    '5953a35ed6005da5a59f46f60ef749ac23b170d206560e8a3d8c71041096aa52'
)
lib=runpy.run_path('audit/massing_house_301840870_c45a5f4/second_pass/scripts/ato_core.py')
frame=Matrix.Translation((lib['ORIGIN_X'],lib['ORIGIN_Y'],0)) @ Matrix.Rotation(lib['THETA_RAD'],4,'Z')
ob=bpy.data.objects['ATO_Manor_Floor1']
inv=frame.inverted() @ ob.matrix_world
bm=bmesh.new()
bm.from_mesh(ob.data)
remove=set()
for f in bm.faces:
    mat=ob.data.materials[f.material_index].name
    x,y,z=inv@f.calc_center_median()
    if mat in ('ATO_Oak_Warm','ATO_Azure_Blue') and -3.87<x<-2.535 and -3.94<y<-.55 and 1.155<z<4.27:
        remove.add(f)
    if mat=='ATO_Walnut_Dark' and -4.05<x<-3.91 and -3.96<y<-.61 and 1.38<z<5.19:
        remove.add(f)
assert len(remove)==13*12+11*10+6,len(remove)
assert all(g in remove for f in remove for v in f.verts for g in v.link_faces)
bmesh.ops.delete(bm,geom=list(remove),context='FACES')
bm.to_mesh(ob.data)
bm.free()
ob.data.update()

b=lib['MeshBuilder']('ATO Manor oak stair and turned gallery rail',
                     {m:bpy.data.materials['ATO_'+m] for m in ('Oak_Warm','Oak_Dark','Walnut_Dark','Flagstone_Foyer')})
oak,dark,walnut='Oak_Warm','Oak_Dark','Walnut_Dark'
box,cyl,prism=b.add_box_uv,b.add_cyl_uv,b.add_prism_vz
# Clipping the original manor at the addition removed the entire foyer top.
box(-9.40,-2.48,-.60,3.59,1.12,1.15,"Flagstone_Foyer")
# Use the existing upper-floor fascia as the final riser. Stop just
# inside the bottom foyer opening and retain the octagonal through-post.
rise=3.10/17
pitch=.25
for i in range(16):
    y=-i*pitch
    top=1.15+(i+1)*rise
    box(-3.86,-2.54,y-pitch,y,top-rise,top-.035,dark)
    box(-3.86,-2.54,y-pitch,y+.016,top-.035,top,oak)
    box(-3.86,-2.54,y+.016,y+.023,top-.031,top-.006,dark)
box(-3.86,-2.54,-4.02,-4,4.25-rise,4.155,dark)


def slope(u0,u1,start,end,z0,z1,h,material):
    prism([(start,z0),(end,z1),(end,z1+h),(start,z0+h)],u0,u1,material)


# Close the exposed sawtooth edges, with a sloping soffit below.
slope(-3.86,-2.54,-.25,-4.00,1.15,4.25-2*rise,.033,dark)
# Carry the exposed side panels down to the soffit on both sides.
for u0,u1 in [(-3.99,-3.86),(-2.54,-2.51)]:
    prism([(0,1.15),(-.25,1.15),(-4,4.25-2*rise),(-4,4.25-rise)],u0,u1,walnut)
slope(-3.99,-3.86,0,-4,1.15,4.25-rise,.26,walnut)
slope(-2.54,-2.51,0,-4,1.15,4.25-rise,.24,dark)
# Balusters are seated on the stringer, with square feet and turned necks.
def rail(y):
    return 2.20-y*rise/pitch


for i in range(27):
    y=-.661-i*.125
    lower=1.41-y*rise/pitch
    upper=rail(y)
    box(-3.959,-3.901,y-.029,y+.029,lower-.022,lower+.154,oak)
    for a,c,r,s in [(.154,.21,.028,.038),(.21,.258,.038,.020),
                    (.258,.51,.020,.013),(.51,.57,.013,.033),
                    (.57,.615,.033,.02),(.615,upper-lower+.014,.02,.023)]:
        cyl(-3.93,y,lower+a,lower+c,r,s,oak,segs=10)
for start,end in [(-.55,-4.01),(-.02,-.35)]:
    slope(-3.974,-3.886,start,end,rail(start),rail(end),.062,walnut)
    slope(-3.984,-3.876,start,end,rail(start)+.062,rail(end)+.062,.024,oak)
cyl(-3.93,-.064,1.15,2.34,.072,.068,walnut,segs=8)
cyl(-3.93,-.064,2.34,2.40,.085,.048,oak,segs=8)
# Molded capital and collar at the underside of the foyer ceiling.
for z0,z1,r0,r1 in [(1.41,1.44,.14,.14),(3.78,3.82,.12,.15),
                    (3.82,3.87,.15,.15),(3.87,3.98,.13,.13),(3.98,4.06,.13,.18),
                    (4.06,4.115,.18,.18),(4.115,4.15,.18,.155),(5.02,5.028,.14,.14)]:
    cyl(-3.98,-.45,z0,z1,r0,r1,walnut,segs=8)
# Bed the upper guard posts in continuous oak shoes and underside fillets.
for z0,z1 in [(4.25,4.276),(5.11,5.13)]:
    box(-4.055,-3.985,-3.96,-.59,z0,z1,walnut)
    box(-3.85,-2.50,-.494,-.426,z0,z1,walnut)
stair=b.build_object(ob.users_collection[0],ob.parent)
stair['campus_role']='stairs'
stair['riser_count']=17
stair['rise_m']=rise
stair['going_m']=pitch
# The former upper storeys were built after the Revive plates. Their
# south rooms, slabs and furniture still occupied the replacement wing.
# Locate the start of each historic mesh by its first slab's SW corner.
for name,corner in [('Floor2_Main',(-11.24,-.56,4.236)),('Floor3_Main',(-5.05,-16.85,7.236)),
                    ('Floor2_Ceil',(-11.22,-.54,7.15)),('Floor3_Ceil',(-5.04,-16.84,9.42))]:
    current=bpy.data.objects['ATO_'+name]
    local=frame.inverted() @ current.matrix_world
    bm=bmesh.new()
    bm.from_mesh(current.data)
    xyz={v:local@v.co for v in bm.verts}
    start=min(v.index for v,p in xyz.items() if all(abs(p[i]-corner[i])<.0002 for i in range(3)))
    print(name,start,len(bm.verts))
    assert start>0 or name.endswith('Ceil')
    pending={v for v in bm.verts if v.index>=start}
    discard=set()
    while pending:
        island={pending.pop()}
        todo=list(island)
        while todo:
            v=todo.pop()
            for edge in v.link_edges:
                w=edge.other_vert(v)
                if w in pending:
                    pending.remove(w)
                    island.add(w)
                    todo.append(w)
        if max(xyz[v].y for v in island)<=-5.54:
            discard.update(island)
        else:
            for v in island:
                if xyz[v].y < -5.54:
                    xyz[v].y=-5.54
                    v.co=local.inverted()@xyz[v]
    bmesh.ops.delete(bm,geom=list(discard),context='VERTS')
    bm.to_mesh(current.data)
    bm.free()
    current.data.update()

# Remove only the loose bedding strips and desk accessories belonging
# to those former rooms. The Revive apartments have separate fitout meshes.
for detail in ob.users_collection[0].all_objects:
    if not detail.name.startswith(('Fitout Detail Bed stripe','Fitout Detail Laptop')):
        continue
    bm=bmesh.new()
    bm.from_mesh(detail.data)
    inv=frame.inverted() @ detail.matrix_world
    vertices={v for v in bm.verts if (inv@v.co).y < -5.54}
    assert all(w in vertices for v in vertices for f in v.link_faces for w in f.verts)
    bmesh.ops.delete(bm,geom=list(vertices),context='VERTS')
    bm.to_mesh(detail.data)
    detail.data.update()
    bm.free()

# The addition's flights all stop 290 mm short of the slab. Bridge those
# breaks and provide guards without narrowing either landing turn.
b=lib['MeshBuilder']('ATO Revive switchback landings and guards',
                     {m:bpy.data.materials['ATO_'+m] for m in ('Oak_Dark','Charcoal_Metal','Paint_White')})
metal='Charcoal_Metal'
levels=(-1.60,1.15,4.25,7.30,10.35)
for edge,left,right,near,far in [(1.4,1.45,4.82,-8.66,-5.94),(8,8.05,11.46,14.8,17.15)]:
    cut=(near+far)/2
    a=left+.24
    c=right-.85
    for i,z in enumerate(levels):
        if i:
            b.add_box_uv(edge,a,near,far,z-.16,z,'Oak_Dark')
            for j in range(13):
                x=a+(right-a)*j/12
                b.add_cyl_uv(x,near-.019,z,z+1.01,.017,.017,metal,segs=8)
            b.add_box_uv(a,right,near-.04,near+.002,z+1.01,z+1.06,metal)
        if i==4:
            # The outgoing half of the top landing borders an open shaft.
            for j in range(10):
                y=near+(cut-near)*j/9
                b.add_cyl_uv(a-.006,y,z,z+1.02,.016,.016,metal,segs=8)
            b.add_box_uv(a-.027,a+.015,near,cut,z+1.02,z+1.06,metal)
            continue
        mid=(z+levels[i+1])/2
        for sign,base,top in [(-1,z,mid),(1,levels[i+1],mid)]:
            y=cut+sign*.064
            step=(top-base)/9
            dx=(c-a)/9
            for j in range(9):
                tread=base+step*(j+(sign<0))
                x=a+j*dx
                # Support the thin tread plates on sloping stringers.
                for k in (.25,.75):
                    rail=base+step*(j+k)+1.01
                    b.add_cyl_uv(x+k*dx,y,tread,rail,.014,.014,metal,segs=8)
            for line in (y,near+.07 if sign<0 else far-.07):
                for h,d,m in [(-.32,.18,metal),(.99,.052,'Oak_Dark')]:
                    b.add_prism_uz([(a,base+h),(c,top+h),(c,top+h+d),(a,base+h+d)],line-.023,line+.023,m)
                if line!=y:
                    for j in (0,4,8):
                        x=a+(j+.5)*dx
                        b.add_cyl_uv(x,line,base+step*(j+(sign<0)),base+step*(j+.5)+1.01,.021,.021,metal,segs=8)
        for v in (near+.07,far-.07):
            b.add_box_uv(c,right-.06,v-.023,v+.023,mid+.99,mid+1.042,'Oak_Dark')
            b.add_cyl_uv(right-.08,v,mid,mid+1.01,.021,.021,metal,segs=8)
return_stairs=b.build_object(ob.users_collection[0],ob.parent)
return_stairs['campus_role']='stairs'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
