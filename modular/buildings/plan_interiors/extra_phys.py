import bpy,bmesh,math,mathutils
A=math.radians(-50.80); UX,UY=math.cos(A),math.sin(A); VX,VY=-UY,UX
def uv(p): return (p.x*UX+p.y*UY, p.x*VX+p.y*VY)
def xy(u,v,z): return mathutils.Vector((u*UX+v*VX,u*UY+v*VY,z))
def trim(o,planes,test):
    bm=bmesh.new(); bm.from_mesh(o.data); M=o.matrix_world; Mi=M.inverted()
    for co,no in planes:
        g=[f for f in bm.faces if -22.6<uv(M@f.calc_center_median())[1]<10 or True]
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=Mi@co,plane_no=(M.to_3x3().transposed()@no).normalized())
    kill=[f for f in bm.faces if test(M@f.calc_center_median())]
    n=len(kill)
    if n:
        bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(o.data)
    bm.free(); return n
Z=xy(0,0,6.75); UN=mathutils.Vector((UX,UY,0)); VN=mathutils.Vector((VX,VY,0)); ZN=mathutils.Vector((0,0,1))
total=0
for o in list(bpy.data.objects):
    n=o.name
    if o.type!='MESH' or not n.startswith('PHYS_Ext'): continue
    if n.startswith(('PHYS_Ext_NWAdd_SE','PHYS_Ext_NWAdd_Win','PHYS_Ext_NWAdd_Trim')):
        total+=trim(o,[(Z,ZN)],lambda c: -15.8<uv(c)[0]<-13.6 and -21.3<uv(c)[1]<8.2 and c.z>6.76)
    elif 'Annex' in n or 'Pavilion' in n:
        total+=trim(o,[(Z,ZN),(xy(-2.1,0,0),UN),(xy(0,8.3,0),VN),(xy(0,-21.8,0),VN),(xy(-14.7,0,0),UN)],
                    lambda c: -14.7<uv(c)[0]<-2.1 and -21.8<uv(c)[1]<8.3 and c.z>6.76)
brick=bpy.data.objects['PHYS_Ext_NWAdd_SE_brick'].data.materials[0]
mat=lambda k: bpy.data.materials[k]
coll=bpy.data.collections['Asset_physics_building']; root=bpy.data.objects['AssetRoot_physics_building']
def prism(name,material,u0,v0,u1,v1,z0,z1):
    V=[xy(u,v,z) for z in (z0,z1) for u,v in ((u0,v0),(u1,v0),(u1,v1),(u0,v1))]
    F=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.materials.append(material)
    o=bpy.data.objects.new(name,me); coll.objects.link(o); o.parent=root
prism('PHYS_Ext_NWLib_SE_brick',brick,-2.54,-21.8,-2.1,8.6,6.75,14.1)
prism('PHYS_Ext_NWLib_SW_brick',brick,-14.9,-21.8,-2.54,-21.36,6.75,14.1)
prism('PHYS_Ext_NWLib_Cornice_SE',mat('PHYS_Ext_VerdigrisCopper'),-2.6,-22.1,-1.8,8.6,14.1,14.7)
prism('PHYS_Ext_NWLib_Cornice_SW',mat('PHYS_Ext_VerdigrisCopper'),-14.9,-22.1,-2.6,-21.3,14.1,14.7)
prism('PHYS_Ext_NWLib_Roof',mat('PHYS_Roof_MembraneLight'),-14.9,-21.5,-2.4,8.6,14.62,14.82)
bpy.ops.wm.save_mainfile(compress=True)
print('stripped',total)
