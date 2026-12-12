"""R05 visual corrections to the frozen R04 Union Club Hotel."""
import hashlib
from pathlib import Path

import bpy
from mathutils import Vector

root=Path(__file__).resolve().parent
source=Path(bpy.data.filepath)
expected="49b0597aeefe8bbc5342cdcbf9505c61b44eff7199943031aadb4ac26913a046"
if hashlib.sha256(source.read_bytes()).hexdigest()!=expected:
    raise ValueError("Use the exact frozen R04 asset")
asset=bpy.data.collections["Asset_massing_union_club_hotel_0d22460"]
entry=bpy.data.collections["UCH 01 Vestibule and vaulted fireplace lounge"]
atrium=bpy.data.collections["UCH 02 Main atrium, bridge, desk and hidden bar"]
parent=bpy.data.objects["AssetRoot"]
off=Vector((235.802,-284.826,0))
plaster=bpy.data.materials["UCH Interior Ivory plaster"]
panel=bpy.data.materials["UCH Interior Blue charcoal panels"]
stone=bpy.data.materials["UCH_Limestone.001"]

def mesh(name, vertices, faces, material, collection=asset):
    data=bpy.data.meshes.new(name)
    data.from_pydata([off+Vector(pos) for pos in vertices],[],faces)
    data.update()
    data.materials.append(material)
    obj=bpy.data.objects.new(name,data)
    collection.objects.link(obj)
    obj.parent=parent
    return obj

def cube(name,box,material,collection=asset):
    x0,x1,y0,y1,z0,z1=box
    ring=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    return mesh(name,[(x,y,z) for z in (z0,z1) for x,y in ring],
                [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],
                material,collection)

# Vision glass needs no diffuse layer. Preserve stronger reflection toward grazing
# angles with the physical IOR. Louvres and brick-infilled bays keep their R04 materials.
for name,rough in (("UCH_Glass",.031),("UCH_SkyGlass",.022),("UCH Interior Clear guard and door glass",.026)):
    material=bpy.data.materials[name]
    bsdf=next(n for n in material.node_tree.nodes if n.bl_idname=="ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value=(.95,.98,.98,1)
    bsdf.inputs["Roughness"].default_value=rough
    bsdf.inputs["Transmission Weight"].default_value=1
    bsdf.inputs["IOR"].default_value=1.46

# Trim only the part of the orthogonal vestibule roof that intrudes below the
# cathedral soffit. Roof outside the east wall and above the adjoining slope stays.
def ceiling(x):
    return 6.885-abs(x-26.85)*(3.4/3.45)

profile=[(27.33,.22),(29.976,.22),(29.976,ceiling(29.976)+.011),(27.33,ceiling(27.33)+.011)]
cut=mesh("Temporary vault clearance",
         [(x,y,z) for y in (10.70,18.25) for x,z in profile],
         [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],plaster)
roof=bpy.data.objects["UCH_Vestibule_Roof"]
bpy.context.view_layer.objects.active=roof
modifier=roof.modifiers.new("Vault envelope clearance","BOOLEAN")
modifier.object=cut
modifier.solver="EXACT"
bpy.ops.object.modifier_apply(modifier=modifier.name)
bpy.data.objects.remove(cut,do_unlink=True)
assert len(roof.data.polygons)>0

for obj in entry.objects:
    if obj.name.startswith("Vaulted plaster ceiling"):
        for vertex in obj.data.vertices:
            vertex.co.z=ceiling(vertex.co.x-off.x)
for y,direction in ((9.18,1),(25.98,-1)):
    lower=3.46
    guide=[(23.57,lower),(30.02,lower),(30.02,ceiling(30.02)),(26.85,6.88),(23.57,ceiling(23.57))]
    face=tuple(range(len(guide))) if direction>0 else tuple(reversed(range(len(guide))))
    mesh("Painted upper gable lining",[(x,y,z) for x,z in guide],[face],plaster,entry)

# Restore the stair opening at both stacked wing boundaries and the upper
# PMU transition. Keep the cuts inside the measured rails and over the landing.
for name,limits in (
    ("UCH_SBody_Walls",(15.64,19.47,8.54,9.00,.30,3.75)),
    ("UCH_CLink_Walls",(15.64,19.47,8.51,8.91,.30,3.75)),
    ("UCH_CLink_Walls",(15.64,19.47,4.49,4.99,2.521,4.87)),
    ("UCH_BlockA_Walls",(15.64,19.47,4.40,4.96,2.521,4.87)),
):
    walls=bpy.data.objects[name]
    tool=cube("Temporary grand stair portal",limits,plaster)
    bpy.context.view_layer.objects.active=walls
    mod=walls.modifiers.new("Grand South Stair clear portal","BOOLEAN")
    mod.object=tool
    mod.solver="EXACT"
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(tool,do_unlink=True)
    assert walls.data.polygons

# The exact exterior perimeter of the canted wing was mistakenly reused as the slab
# edge. Move the slabs inward to terminate behind the masonry and eliminate coplanar
# dark bands while preserving the split story datums and existing carved spandrels.
for obj in bpy.data.objects:
    if not obj.name.startswith("Canted bay stepped slab"):
        continue
    points=[tuple((v.co-off)[:2]) for v in obj.data.vertices]
    center=Vector((4.17,2.145))
    for v,(x,y) in zip(obj.data.vertices,points):
        q=Vector((x,y))-center
        q.x*=.54
        q.y*=.90
        xy=center+q
        v.co.x=xy.x+off.x
        v.co.y=xy.y+off.y
cube("Canted bay return stone infill",(4.60,4.725,4.075,4.29,.002,10.29),stone)

# Define the photographed blue-black trim along the solid curtain-wall piers.
for y0,y1 in ((11.96,12.405),(14.23,14.53),(16.69,16.97),(19.03,19.42)):
    cube("West atrium paneled pier",(5.349,5.470,y0,y1,.051,6.410),panel,atrium)
    cube("West atrium pier molding",(5.466,5.502,y0+.044,y1-.044,.21,6.18),panel,atrium)
cube("West atrium paneled north wall",(5.52,9.81,19.87,19.98,.056,6.39),panel,atrium)
cube("West atrium low charcoal base",(5.54,9.79,19.824,19.91,.052,.22),panel,atrium)
fabrics=[]
for i,color in enumerate(((.48,.439,.365,1),(.05,.055,.055,1),(.25,.233,.197,1))):
    m=bpy.data.materials.new("UCH West lounge woven rug tone "+str(i))
    m.use_nodes=True
    bsdf=m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value=color
    bsdf.inputs["Roughness"].default_value=.90
    fabrics.append(m)
for lx,ly in ((6.36,12.15),(6.36,15.76)):
    vertices=[]
    faces=[]
    tones=[]
    for i in range(35):
        for j in range(38):
            x=lx+i*.082
            y=ly+j*.082
            n=len(vertices)
            vertices.extend([(x,y,.059),(x+.082,y,.059),(x+.082,y+.082,.059),(x,y+.082,.059)])
            faces.append((n,n+1,n+2,n+3))
            square=(i%8,j%8)
            tones.append(2 if (i<2 or j<2 or i>32 or j>35) else int(
                (square[0]<4 and square[1]<4) or (square[0]>=4 and square[1]>=4 and (i-j)%4<2)
            ))
    rug=mesh("West atrium woven lounge rug",vertices,faces,fabrics[0],atrium)
    for m in fabrics[1:]:
        rug.data.materials.append(m)
    for face,tone in zip(rug.data.polygons,tones):
        face.material_index=tone

# Round the upholstered masses without altering room layouts or regular windows.
soft_materials={"UCH Interior Grey linen upholstery","UCH Interior Cognac leather",
                "UCH Interior Blue wool","UCH Interior White cotton",
                "UCH Interior Old gold fabric"}
for obj in asset.all_objects:
    if obj.type!="MESH" or not any(t in obj.name.lower() for t in
            ("sofa","chair","lounge seating","library landing","banquette","pillow","cushion","headboard","mattress")):
        continue
    if not any(m and m.name in soft_materials for m in obj.data.materials):
        continue
    bevel=obj.modifiers.new("Rounded upholstery edges","BEVEL")
    bevel.width=.033
    bevel.segments=3
    bevel.use_clamp_overlap=True

asset["PMUC revision"]="R05"
asset["R04 input SHA256"]=expected
bpy.context.preferences.filepaths.save_version=0
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(root/source.name),compress=True)
