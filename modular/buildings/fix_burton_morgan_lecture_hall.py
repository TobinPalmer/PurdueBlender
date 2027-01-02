"""Turn Burton Morgan lecture hall 121 to face room 129 and curve its tiers, per drive_mrgn-1.pdf.

Run once, from the repo root, on asset sha256 fc828f3e...: running it twice undoes the turn.
"""
import hashlib
import bpy,bmesh,mathutils,collections
def islands(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen=set()
    for v in bm.verts:
        if v in seen: continue
        st=[v]; seen.add(v); part=[]
        while st:
            a=st.pop(); part.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        yield bm,part
def bbox(o,part):
    pts=[o.matrix_world@v.co for v in part]
    return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
ASSET='modular/buildings/burton_morgan_center.blend'
import os
ASSET=os.path.abspath(ASSET)
assert hashlib.sha256(open(ASSET,'rb').read()).hexdigest().startswith('fc828f3e'),'already changed or newer asset'
bpy.ops.wm.open_mainfile(filepath=ASSET,load_ui=False)
XC,YC,HALF,SAG=-5.15,-3.61,6.25,0.85
V=mathutils.Vector
def in_hall(o,lo,hi):
    if not (lo[0]>-11.6 and hi[0]<1.3 and lo[1]>-12.95 and hi[1]<5.55 and hi[2]<8.2): return False
    k=o.name
    if k.startswith('MRGN_Furn_'): return True
    if k.startswith('MRGN_Trim_'):
        return not (lo[1]>2.0 and hi[1]<3.9 and lo[2]>1.0 and hi[2]<3.6) and 'Baseboard' not in k
    if k in ('MRGN_Int_MRGN_Maple','MRGN_Int_MRGN_WallAccent','MRGN_Int_MRGN_Walnut'): return hi[1]<-8
    return False
bend=lambda x: -SAG*max(0.0,1-((x-XC)/HALF)**2)
moved={}
for o in [o for o in bpy.data.objects if o.type=='MESH']:
    me=o.data; M=o.matrix_world; Mi=M.inverted()
    bm=None; parts=[]
    for bm_,part in islands(o):
        bm=bm_
        lo,hi=bbox(o,part)
        if in_hall(o,lo,hi): parts.append(part)
    if not parts: continue
    assert me.users==1
    # turn the hall contents half a turn: the front moves to the room 129 end
    for part in parts:
        for v in part:
            p=M@v.co; v.co=Mi@V((2*XC-p.x,2*YC-p.y,p.z))
    # curve the seating tiers (long parts are subdivided, small ones move rigidly)
    tag=bm.verts.layers.int.new('hall_row')
    def walk():
        seen=set()
        for v in bm.verts:
            if v in seen: continue
            st=[v]; seen.add(v); part=[]
            while st:
                a=st.pop(); part.append(a)
                for e in a.link_edges:
                    b=e.other_vert(a)
                    if b not in seen: seen.add(b); st.append(b)
            yield part
    edges=set()
    for part in walk():
        lo,hi=bbox(o,part)
        if in_hall(o,lo,hi) and -11.2<(lo[1]+hi[1])/2<-0.9 and hi[2]<4.0:
            if hi[0]-lo[0]>1.0:
                for v in part:
                    v[tag]=1
                    for e in v.link_edges:
                        if abs((M@e.verts[0].co).x-(M@e.verts[1].co).x)>1.0: edges.add(e)
            else:
                d=bend((lo[0]+hi[0])/2)
                for v in part:
                    p=M@v.co; v.co=Mi@V((p.x,p.y+d,p.z))
    if edges:
        bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=15,use_grid_fill=True)
        # every vertex of a long part, old or new, follows the curve
        for part in walk():
            if any(v[tag] for v in part):
                for v in part:
                    p=M@v.co; v.co=Mi@V((p.x,p.y+bend(p.x),p.z))
    bm.verts.layers.int.remove(tag)
    rows=edges
    bm.normal_update()
    bm.to_mesh(me); me.update()
    moved[o.name]=(len(parts),len(rows))
print('MOVED',moved)
bpy.ops.wm.save_as_mainfile(filepath=ASSET,compress=True)
