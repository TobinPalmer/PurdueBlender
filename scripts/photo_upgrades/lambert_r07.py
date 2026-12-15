import hashlib
import math
import runpy
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix,Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==(
    'fb84b6a90e7ff16211f071eb01e7c310bb45154428fa6cb62bc9c04caed00958'
)
lib=runpy.run_path('modular/buildings/build_lambert_fieldhouse_second_pass.py')
W=lib['W']
R=Matrix.Rotation(-lib['THETA'],3,'Z')
objects=bpy.data.objects
struct=objects['LAMB_Fieldhouse_Trusses_Track']
furn=objects['LAMB_Furniture_Gym_Signage']
col=struct.users_collection[0]
mats={m.name[5:]:m for m in bpy.data.materials if m.name.startswith('LAMB_')}

# SV06 and SV15 show two narrow lights in each full-height pale leaf.
glazing=objects['LAMB_Glazing_Doors_Lanterns']
bm=bmesh.new()
bm.from_mesh(glazing.data)
coords={v:R@v.co for v in bm.verts}
remove=set()
B=lib['MeshBuilder']
fixed=B('Lambert • Spectator thresholds and jambs',mats)
mats['Spectator']=lib['make_clear_glass_mat']('LAMB_Spectator',(.19,.21,.24))
for side,sign,x,y in [('west',-1,-49.52,20.43),('east',1,49.08,19.97)]:
    for bay in range(3):
        cy=y+(bay-1)*5.4
        # Span the 360 mm void between each landing and the sill.
        lo,hi=sorted([x+sign*.21,x+sign*.57])
        fixed.box(lo,hi,cy-2.17,cy+2.17,0,.36,'Limestone_Indiana')
        lo,hi=sorted([x-sign*.21,x-sign*.23])
        fixed.box(lo,hi,cy-2.17,cy+2.17,.09,.22,'Concrete_Gray')
        for pair in (-1,1):
            mid=cy+pair*1.165
            old={v for v,(u,w,z) in coords.items() if abs(x-u)<.09 and abs(w-mid)<.961 and .359<z<2.741}
            assert len(old)>160,len(old)
            remove.update(old)
            fixed.box(x-.08,x+.08,mid-1.005,mid+1.005,2.67,2.74,'Frame_White')
            for hand in (-1,1):
                key=f'{side}/{bay+1}/{1 if pair<0 else 2}/{1 if hand<0 else 2}'
                hinge=mid+hand*.914
                lo,hi=sorted([mid+hand*.925,mid+hand*1.005])
                fixed.box(x-.08,x+.08,lo,hi,.36,2.67,'Frame_White')
                d=B('Lambert • Spectator '+key,mats)
                def part(a,b,c,e,z0,z1,material='Frame_White'):
                    u0,u1=sorted((x+sign*a,x+sign*b))
                    v0,v1=sorted((hinge-hand*c,hinge-hand*e))
                    d.box(u0,u1,v0,v1,z0,z1,material)
                for a,b in ((0,.105),(.411,.491),(.797,.902)):
                    part(-.033,.033,a,b,.692,2.51)
                for a,b in ((.105,.411),(.491,.797)):
                    for z0,z1 in ((.692,1.292),(1.372,2.51)):
                        part(-.005,.005,a,b,z0,z1,'Spectator')
                    part(-.033,.033,a,b,1.292,1.372)
                part(-.033,.033,0,.902,.373,.692)
                part(-.033,.033,0,.902,2.51,2.662)
                for z in (.55,1.47,2.48):
                    part(.033,.048,0,.05,z,z+.095,'Metal_DarkBronze')
                for z in (1.195,1.449):
                    part(.033,.103,.815,.846,z,z+.031,'Chrome')
                part(.103,.126,.815,.846,1.195,1.48,'Chrome')
                part(-.081,-.033,.11,.79,1.301,1.363,'Chrome')
                door=d.finalize(col)
                door.parent=struct.parent
                pivot=Vector(W(x+sign*.048,hinge,.373))
                door.data.transform(Matrix.Translation(-pivot))
                door.location=pivot
                door['campus_role'],door['campus_action']='door','swing'
                door['campus_id']='lambert/spectator/'+key
                door['campus_axis'],door['campus_open_deg']='Z',90.*sign*hand
assert all(e.other_vert(v) in remove for v in remove for e in v.link_edges)
bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
bm.to_mesh(glazing.data)
bm.free()
fixed.finalize(col).parent=struct.parent
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
