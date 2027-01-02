"""blender -b asset.blend --python texture.py
Bake the procedural brick / stone / noise materials to packed image textures (so they show in viewports and
glTF exports), box-project metre-scaled UVs, and make viewport colors match the material colors.
Colors and brick sizes are taken from the existing material node settings."""
import bpy, bmesh, math, zlib, numpy as np, mathutils
Z=mathutils.Vector((0,0,1))
def srgb(c): c=np.clip(c,0,1); return np.where(c<=0.0031308,c*12.92,1.055*np.power(c,1/2.4)-0.055)
def image(name,rgb):
    h,w,_=rgb.shape
    img=bpy.data.images.get(name) or bpy.data.images.new(name,w,h,alpha=True)
    a=np.ones((h,w,4),np.float32); a[:,:,:3]=srgb(rgb); img.pixels.foreach_set(a.ravel()); img.file_format='PNG'; img.pack(); return img
def noise(h,w,cells,rng):
    g=rng.random((cells,cells)); y=np.arange(h)*cells/h; x=np.arange(w)*cells/w
    y0=y.astype(int); x0=x.astype(int); fy=(y-y0)[:,None]; fx=(x-x0)[None,:]; y1=(y0+1)%cells; x1=(x0+1)%cells
    return (g[y0][:,x0]*(1-fx)*(1-fy)+g[y0][:,x1]*fx*(1-fy)+g[y1][:,x0]*(1-fx)*fy+g[y1][:,x1]*fx*fy)
def brick(c1,c2,mortar,bw,bh,ms,mult,rng):
    nx=max(2,int(round(2.4/bw))); ny=max(2,int(round(1.2/bh/2))*2); tw,th=nx*bw,ny*bh
    W=H=512
    x=(np.arange(W)+0.5)/W*tw; y=(np.arange(H)+0.5)/H*th
    row=(y/bh).astype(int); X=x[None,:]+(row%2)[:,None]*bw/2; col=(X/bw).astype(int)%nx
    r=rng.random((ny,nx)); t=r[row[:,None],col][:,:,None]
    rgb=np.array(c1)*(1-t)+np.array(c2)*t
    fx=(X%bw); fy=(y%bh)[:,None]
    j=max(ms,tw/W*1.2)
    m=(fx<j)|(fy<j)
    rgb=np.where(m[:,:,None],np.array(mortar),rgb)
    rgb=rgb*(mult*(0.94+0.12*noise(H,W,48,rng))[:,:,None])
    return rgb,(tw,th)
def speckle(base,amount,rng,chips=False):
    W=H=256
    n=0.6*noise(H,W,12,rng)+0.4*noise(H,W,96,rng)
    rgb=np.array(base)[None,None,:]*(1+amount*(n-0.5)*2)[:,:,None]
    if chips:
        for thr,k in ((0.80,1.22),(0.16,0.72)):
            c=noise(H,W,128,rng); m=(c>thr) if thr>0.5 else (c<thr); rgb=np.where(m[:,:,None],rgb*k,rgb)
    return rgb,(2.0,2.0)
def wood(base,rng):
    W=H=256
    y=np.arange(H)[:,None]/H; x=np.arange(W)[None,:]/W
    g=np.sin(2*math.pi*(x*14+1.6*noise(H,W,6,rng)))*0.5+0.5
    rgb=np.array(base)[None,None,:]*(0.82+0.3*g+0.08*(noise(H,W,64,rng)-0.5))[:,:,None]
    return rgb,(1.2,2.4)
def principled(m):
    return next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.node_tree else None
tiles={}; done=[]
INT={'PlanInt_slab':('terrazzo',(0.34,0.27,0.18)),'PlanInt_stair':('terrazzo',(0.24,0.24,0.26)),
     'PlanInt_wall':('paint',(0.86,0.79,0.62)),'PlanInt_door':('wood',(0.36,0.19,0.09)),'PlanInt_desk':('wood',(0.55,0.36,0.18))}
for m in list(bpy.data.materials):
    p=principled(m)
    if not p: continue
    rng=np.random.default_rng(zlib.crc32(m.name.encode()))
    bn=next((n for n in m.node_tree.nodes if n.type=='TEX_BRICK'),None)
    nn=next((n for n in m.node_tree.nodes if n.type=='TEX_NOISE'),None)
    has_img=any(n.type=='TEX_IMAGE' for n in m.node_tree.nodes)
    res=None; rough=None
    if m.name in INT:
        kind,c=INT[m.name]
        res=wood(c,rng) if kind=='wood' else speckle(c,0.03 if kind=='paint' else 0.08,rng,kind=='terrazzo')
    elif not has_img and bn:
        s=bn.inputs['Scale'].default_value
        mult=1.0
        if any(n.type in ('MIX','MIX_RGB') and getattr(n,'blend_type','')=='MULTIPLY' for n in m.node_tree.nodes):
            mult=0.94 if any(n.type=='VALTORGB' for n in m.node_tree.nodes) else 0.80
        res=brick(bn.inputs['Color1'].default_value[:3],bn.inputs['Color2'].default_value[:3],bn.inputs['Mortar'].default_value[:3],
                  bn.inputs['Brick Width'].default_value/s,bn.inputs['Row Height'].default_value/s,bn.inputs['Mortar Size'].default_value/s,mult,rng)
    elif not has_img and nn:
        res=speckle(m.diffuse_color[:3],0.09,rng)
    if res:
        rgb,tile=res
        img=image('tex_'+m.name.replace(' ','_'),rgb)
        t=m.node_tree
        if has_img: t=None
        for l in (list(t.links) if t else []):
            if l.to_node==p and l.to_socket.name in ('Base Color','Normal'): t.links.remove(l)
        for n in (list(t.nodes) if t else []):
            if n.type in ('TEX_BRICK','TEX_NOISE','TEX_COORD','MAPPING','SEPXYZ','COMBXYZ','MATH','MIX','MIX_RGB','VALTORGB','BUMP') and not (n.type=='MIX' and any(l.to_node.type=='OUTPUT_MATERIAL' for o in n.outputs for l in o.links)):
                t.nodes.remove(n)
        if t:
            tx=t.nodes.new('ShaderNodeTexImage'); tx.image=img; t.links.new(tx.outputs['Color'],p.inputs['Base Color']); t.nodes.active=tx
        mean=rgb.reshape(-1,3).mean(0)
        m.diffuse_color=(float(mean[0]),float(mean[1]),float(mean[2]),m.diffuse_color[3])
        tiles[m.name]=tile; done.append(m.name)
    elif not has_img and not p.inputs['Base Color'].is_linked:
        c=p.inputs['Base Color'].default_value; a=p.inputs['Alpha'].default_value
        m.diffuse_color=(c[0],c[1],c[2],a if a<1 else 1.0)
    p2=principled(m)
    if p2 and not p2.inputs['Roughness'].is_linked: m.roughness=p2.inputs['Roughness'].default_value
seen=set()
for o in bpy.data.objects:
    if o.type!='MESH' or o.data.name in seen: continue
    seen.add(o.data.name); me=o.data
    idx={i:tiles[mt.name] for i,mt in enumerate(me.materials) if mt and mt.name in tiles}
    if not idx: continue
    uv=me.uv_layers.active or me.uv_layers.new(name='UVMap')
    n=len(me.loops); data=np.empty(n*2,np.float32); uv.data.foreach_get('uv',data)
    M=o.matrix_world; R=M.to_3x3()
    co=[M@v.co for v in me.vertices]
    for f in me.polygons:
        if f.material_index not in idx: continue
        tw,th=idx[f.material_index]
        nv=(R@f.normal).normalized(); t=Z.cross(nv)
        if t.length<1e-3: t=mathutils.Vector((1,0,0))
        t.normalize(); b=nv.cross(t)
        for li in f.loop_indices:
            p=co[me.loops[li].vertex_index]; data[2*li]=p.dot(t)/tw; data[2*li+1]=p.dot(b)/th
    uv.data.foreach_set('uv',data)
bpy.ops.wm.save_mainfile(compress=True)
print('textured',len(done),done)
