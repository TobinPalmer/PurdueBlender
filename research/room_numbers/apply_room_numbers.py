"""Place room-number text labels on the floors of one building library.
usage: blender -b --factory-startup --disable-autoexec <bld>.blend --python apply_room_numbers.py -- spec.json report.json out.blend
Only numbers read from a plan sheet are listed in the spec. A label is dropped when
there is no floor under it or when it cannot be placed clear of model walls."""
import bpy,sys,json,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
spec_p,rep_p,out=sys.argv[sys.argv.index('--')+1:][:3]
spec=json.load(open(spec_p))
bid=spec['building']
for o in [o for o in bpy.data.objects if o.name.startswith('RoomNo_')]:
    cu=o.data; bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
dg=bpy.context.evaluated_depsgraph_get()
V=[];F=[]
for o in bpy.data.objects:
    if o.type!='MESH' or o.hide_render: continue
    ev=o.evaluated_get(dg); me=ev.to_mesh(); me.calc_loop_triangles(); mw=o.matrix_world; n=len(V)
    V+=[mw@v.co for v in me.vertices]
    F+=[[n+i for i in t.vertices] for t in me.loop_triangles]
    ev.to_mesh_clear()
bvh=BVHTree.FromPolygons(V,F)
def fit(pts):
    # independent x and y linear fit: plan pixel -> model metres (plans are north-up / axis aligned after 'rot')
    def lin(a,b):
        n=len(a);ma=sum(a)/n;mb=sum(b)/n
        k=sum((x-ma)*(y-mb) for x,y in zip(a,b))/sum((x-ma)**2 for x in a)
        return lambda v:mb+k*(v-ma)
    return pts
def affine(pts):
    # least-squares affine from >=3 (px,py,X,Y)
    def solve(M,v):
        n=3;A=[M[i]+[v[i]] for i in range(n)]
        for c in range(n):
            p=max(range(c,n),key=lambda r:abs(A[r][c]));A[c],A[p]=A[p],A[c]
            for r in range(n):
                if r!=c:
                    f=A[r][c]/A[c][c];A[r]=[a-f*b for a,b in zip(A[r],A[c])]
        return [A[i][3]/A[i][i] for i in range(n)]
    rows=[(p[0],p[1],1.0) for p in pts]
    M=[[sum(r[i]*r[j] for r in rows) for j in range(3)] for i in range(3)]
    cx=solve(M,[sum(r[i]*p[2] for r,p in zip(rows,pts)) for i in range(3)])
    cy=solve(M,[sum(r[i]*p[3] for r,p in zip(rows,pts)) for i in range(3)])
    res=max(math.hypot(cx[0]*p[0]+cx[1]*p[1]+cx[2]-p[2],cy[0]*p[0]+cy[1]*p[1]+cy[2]-p[3]) for p in pts)
    return (lambda px,py:(cx[0]*px+cx[1]*py+cx[2],cy[0]*px+cy[1]*py+cy[2])),res
def floor_hit(x,y,z):
    h=bvh.ray_cast(Vector((x,y,z+0.45)),Vector((0,0,-1)),0.9)
    if h[0] is None or abs(h[1].z)<0.7: return None
    return h[0].z
def clear(x,y,z,w,h):
    # no vertical geometry crossing the label footprint between knee and head height
    for zz in (z+0.35,z+1.2,z+2.0):
        for dy in (-h/2,0,h/2):
            if bvh.ray_cast(Vector((x-w/2,y+dy,zz)),Vector((1,0,0)),w)[0] is not None: return False
        for dx in (-w/2,-w/4,0,w/4,w/2):
            if bvh.ray_cast(Vector((x+dx,y-h/2,zz)),Vector((0,1,0)),h)[0] is not None: return False
    return True
mat=bpy.data.materials.get('RoomNo_ink') or bpy.data.materials.new('RoomNo_ink')
mat.diffuse_color=(0.55,0.02,0.02,1); mat.use_nodes=True
b=mat.node_tree.nodes.get('Principled BSDF')
b.inputs['Base Color'].default_value=(0.55,0.02,0.02,1)
b.inputs['Emission Color'].default_value=(0.55,0.02,0.02,1)
b.inputs['Emission Strength'].default_value=0.6
col=bpy.data.collections.get('Asset_'+bid) or bpy.context.scene.collection
root=bpy.data.objects.get('AssetRoot_'+bid)
rep={'building':bid,'placed':[],'skipped':[],'fit_residual_m':{}}
for fl in spec['floors']:
    T,res=affine(fl['control']); rep['fit_residual_m'][fl['name']]=round(res,2)
    size=fl.get('size',spec.get('size',0.55))
    for num,px,py in fl['rooms']:
        x0,y0=T(px,py); found=None; why='no floor under plan position'
        offs=sorted([(dx*0.2,dy*0.2) for dx in range(-5,6) for dy in range(-5,6)],key=lambda o:o[0]**2+o[1]**2)
        for s in (size,size*0.75):
            w=len(num)*s*0.62; h=s*0.85
            for dx,dy in offs:
                if math.hypot(dx,dy)>1.0: continue
                x,y=x0+dx,y0+dy; z=floor_hit(x,y,fl['z'])
                if z is None: continue
                why='model wall or object crosses plan position'
                if clear(x,y,z,w,h): found=(x,y,z,s); break
            if found: break
        if not found: rep['skipped'].append([fl['name'],num,why,round(x0,1),round(y0,1)]); continue
        x,y,z,s=found
        cu=bpy.data.curves.new(f"RoomNo_{fl['name']}_{num}",'FONT'); cu.body=num; cu.size=s
        cu.align_x='CENTER'; cu.align_y='CENTER'; cu.materials.append(mat)
        o=bpy.data.objects.new(cu.name,cu); col.objects.link(o); o.location=(x,y,z+0.025)
        if root: o.parent=root; o.matrix_parent_inverse=root.matrix_world.inverted()
        o['room_number']=num; o['floor']=fl['name']; o['plan_source']=fl['source']
        rep['placed'].append([fl['name'],num,round(x,2),round(y,2),round(z,2)])
head=open(bpy.data.filepath,'rb').read(4)
bpy.ops.wm.save_as_mainfile(filepath=out,compress=head!=b'BLEN',copy=True,relative_remap=False)
json.dump(rep,open(rep_p,'w'))
print('PLACED',len(rep['placed']),'SKIPPED',len(rep['skipped']),'residual',rep['fit_residual_m'])
