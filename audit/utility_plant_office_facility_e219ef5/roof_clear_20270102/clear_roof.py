import bpy,bmesh
from mathutils import Vector
def islands(bm):
    seen=set()
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); isl=[v]
        while st:
            a=st.pop()
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b); isl.append(b)
        yield isl
o=bpy.data.objects['UPOF_Roofs_And_HVAC']; mw=o.matrix_world; bm=bmesh.new(); bm.from_mesh(o.data)
roof=lambda x: 8.25+(x-95.57)/(113.85-95.57)*1.66
kill=[]; left=[]
for isl in islands(bm):
    P=[mw@v.co for v in isl]
    lo=[min(p[i] for p in P) for i in range(3)]; hi=[max(p[i] for p in P) for i in range(3)]
    inside=lo[0]>95.8 and hi[0]<113.6 and lo[1]>-1063.9 and hi[1]<-1040.4
    on_roof= lo[2]>roof(lo[0])-0.25 and hi[2]>8.2
    if inside and on_roof and hi[0]-lo[0]<3.6 and hi[1]-lo[1]<3.6: kill+=isl
    elif hi[2]-roof((lo[0]+hi[0])/2)>0.12 and hi[2]>8.2: left.append(([round(a,2) for a in lo],[round(a,2) for a in hi],len(isl)))
print('K verts',len(kill),'left',len(left))
for r in left[:12]: print('K',r)
bmesh.ops.delete(bm,geom=kill,context='VERTS'); bm.to_mesh(o.data); o.data.update()
bpy.ops.wm.save_as_mainfile(filepath='//../../../modular/buildings/utility_plant_office_facility_e219ef5.blend',compress=True,copy=True)
