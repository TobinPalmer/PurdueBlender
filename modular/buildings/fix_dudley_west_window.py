# blender -b dudley_hall.blend --python this.py -- OUT.blend
# Moves the west glazing of the cantilevered zinc box off-centre, as photographed:
# about 25% zinc on the north (left) side, a slim zinc edge at the south corner.
import bpy,bmesh,sys,hashlib
ob=bpy.data.objects['Dudley_Exterior_Shell']
def sig(o): return hashlib.sha1(repr([tuple(v.co) for v in o.data.vertices]).encode()).hexdigest()
others={o.name:sig(o) for o in bpy.data.objects if o.type=='MESH' and o!=ob}
OLD=(-29.17,-12.15); NEW=(-29.97,-15.69)
f=lambda y: NEW[0]+(y-OLD[0])*(NEW[1]-NEW[0])/(OLD[1]-OLD[0])
bm=bmesh.new(); bm.from_mesh(ob.data); M=ob.matrix_world; Mi=M.inverted()
seen=set(); moved=0; piers=0
for v in bm.verts:
    if v in seen: continue
    st=[v]; seen.add(v); c=[]
    while st:
        a=st.pop(); c.append(a)
        for e in a.link_edges:
            b=e.other_vert(a)
            if b not in seen: seen.add(b); st.append(b)
    w=[M@a.co for a in c]
    x0,x1=min(p.x for p in w),max(p.x for p in w); y0,y1=min(p.y for p in w),max(p.y for p in w)
    z0,z1=min(p.z for p in w),max(p.z for p in w)
    if z0<8.35 or z1>20.85: continue
    if x0>161.55 and x1<162.10 and x1-x0>0.4:            # zinc piers beside the window
        if y0>-12.3: lo,hi=f(-12.17),y1; piers+=1        # north pier widens
        elif y1<-29.0: lo,hi=y0,-29.95; piers+=1         # south pier narrows
        else: continue
        for a,p in zip(c,w):
            p.y=lo if p.y<(y0+y1)/2 else hi; a.co=Mi@p
    elif x0>161.98 and x1<162.22 and y0>-29.2 and y1<-12.1:  # glass, spandrels, frames
        mid=(y0+y1)/2
        for a,p in zip(c,w):
            p.y=p.y+f(mid)-mid if y1-y0<0.1 else f(p.y); a.co=Mi@p
        moved+=1
bm.to_mesh(ob.data); bm.free(); ob.data.update()
print("moved",moved,"piers",piers,"others_unchanged",all(sig(bpy.data.objects[k])==v for k,v in others.items()),"validate_changed",ob.data.validate())
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1],compress=True,copy=True)
