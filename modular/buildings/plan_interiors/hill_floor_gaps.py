# Hillenbrand wing A: close the openings left in the floors and ceilings after hill.py removed the generic
# partitions, stair and shaft walls. Two 0.7 m slits crossed the corridors and a 4.4 x 3.1 m shaft stood
# open in the junction on floors 2-8 (on no sheet). The new elevator lobby (3H04 on hill-3) had no floor.
# Run once after hill.py: blender -b <model.blend> --python hill_floor_gaps.py -- <out.blend>
import bpy,bmesh,sys
NAME='massing_hillenbrand_hall_a71e418'
coll=bpy.data.collections['Asset_'+NAME]
assert 'HILL_A_Floor_Infill' not in bpy.data.objects,'already applied'
F=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
def make(name,mat,boxes):
    vs=[];fs=[]
    for x0,y0,x1,y1,z0,z1 in boxes:
        n=len(vs)
        vs+=[(x,y,z) for z in (z0,z1) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))]
        fs+=[[i+n for i in f] for f in F]
    me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.materials.append(bpy.data.materials[mat])
    coll.objects.link(bpy.data.objects.new(name,me))
slit_ns=(-1130.4,-64.8,-1129.7,-50.8)
slit_ew=(-1130.4,-50.8,-1115.9,-50.1)
shaft=(-1125.5,-59.9,-1121.1,-56.8)
lobby=(-1121.95,-67.8,-1115.45,-64.8)
floor=[];ceil=[]
for fl in range(1,9):
    top=0.04 if fl==1 else 3.89+3.1*(fl-2)
    rects=[slit_ns,lobby]
    if fl not in (2,3): rects.append(slit_ew)
    if fl>1: rects.append(shaft)
    floor+=[r+(top-(0.03 if fl==1 else 0.08),top) for r in rects]
    # ceiling over this floor, same openings as the slab above it
    c=3.67 if fl==1 else 6.77+3.1*(fl-2)
    rects=[slit_ns,lobby,shaft]
    if fl+1 not in (2,3): rects.append(slit_ew)
    ceil+=[r+(c,c+0.14) for r in rects]
make('HILL_A_Floor_Infill','Hill_Carpet_Corridor',floor)
make('HILL_A_Ceiling_Infill','Hill_Ceiling_White',ceil)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True,copy=True)
