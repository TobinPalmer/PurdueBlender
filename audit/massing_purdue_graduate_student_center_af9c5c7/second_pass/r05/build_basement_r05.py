"""Add the photographed PGSC study room and an estimated basement stair. R05 opens the lower walk beside the stair."""
import hashlib
import json
import math
from pathlib import Path

import bpy
from mathutils import Vector

source=Path(bpy.data.filepath)
expected="d77f90a9a807fa37bd0232d9c74539d07a068e23449f129a5b9ed031bec388ac"
assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
output=Path(__file__).resolve().parent/"massing_purdue_graduate_student_center_af9c5c7.blend"
asset=bpy.data.collections["Asset_massing_purdue_graduate_student_center_af9c5c7"]
root=bpy.data.objects["AssetRoot_massing_purdue_graduate_student_center_af9c5c7"]
lower=bpy.data.collections.new("PGSC Below-grade study and stair")
asset.children.link(lower)

def mat(name,color,rough=.65):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=rough
    return m

ivory=mat("PGSC basement cream block",(.72,.66,.53))
charcoal=mat("PGSC basement slate steel",(.043,.054,.083))
gold=mat("PGSC basement painted gold",(.55,.355,.12),.48)
carpet=mat("PGSC basement woven blue-grey",(.205,.271,.305),.93)
teal=mat("PGSC basement teal seating",(.045,.24,.265),.76)
steel=mat("PGSC basement black powder coat",(.045,.047,.052),.43)
oak=mat("PGSC basement door",(.43,.34,.22),.55)
grey=mat("PGSC basement grey laminate",(.34,.35,.31),.49)
lens=mat("PGSC basement luminaire lens",(.94,.96,1),.55)
p=lens.node_tree.nodes["Principled BSDF"]
p.inputs["Emission Color"].default_value=(.92,.97,1,1)
p.inputs["Emission Strength"].default_value=3.5
batches={}

def box(material,a,b,c,d,lo,hi):
    if min(c-a,d-b,hi-lo)<=0:
        return
    vertices,faces=batches.setdefault(material,([],[]))
    ring=((a,b),(c,b),(c,d),(a,d))
    base=len(vertices)
    vertices.extend([(x,y,z) for z in (lo,hi) for x,y in ring])
    faces.extend([tuple(base+i for i in f) for f in ((3,2,1,0),(4,5,6,7),(0,1,5,4),
        (1,2,6,5),(2,3,7,6),(3,0,4,7))])

def emit(name,material,collection=lower):
    if material not in batches:
        return
    vertices,faces=batches.pop(material)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    collection.objects.link(ob)
    ob.parent=root
    mesh.materials.append(material)
    return ob

floor=bpy.data.objects["PGSC interior floor | schematic"]
bpy.context.view_layer.objects.active=floor
solid=floor.modifiers.new("Ground slab thickness","SOLIDIFY")
solid.thickness=.16
solid.offset=-1
bpy.ops.object.modifier_apply(modifier=solid.name)
box(ivory,-1.03,2.32,.20,7.96,-.30,.12)
cutter=emit("Temporary stair hole",ivory)
cut=floor.modifiers.new("Clear basement stair well","BOOLEAN")
cut.operation="DIFFERENCE"
cut.solver="EXACT"
cut.object=cutter
bpy.ops.object.modifier_apply(modifier=cut.name)
bpy.data.objects.remove(cutter,do_unlink=True)

z=-3.40
box(carpet,-6.45,-1.82,-1.97,7.93,z-.16,z)
box(ivory,-1.98,1.88,.20,7.96,z-.16,z)
box(ivory,-6.60,-1.97,-6.44,8.09,z,-.28)
box(ivory,-6.44,-1.97,-1.97,-1.81,z,-.28)
box(ivory,-6.44,7.93,.21,8.09,z,-.28)
for v0,v1 in [(-1.82,6.23),(7.20,7.93)]:
    box(ivory,-2.10,v0,-1.96,v1,z,-.28)
box(ivory,-2.10,6.23,-1.96,7.20,z+2.10,-.28)
box(ivory,.20,1.90,.31,7.96,z,.95)
box(ivory,-6.45,-1.82,-1.98,7.93,-.35,-.22)
for i in range(20):
    y=2.32+i*.257
    hi=.03-(i+1)*(.03-z)/20
    box(grey,-1.03,y,.20,y+.257,hi-.19,hi)
    if i%3==0:
        box(steel,-1.02,y+.01,-.98,y+.049,hi,hi+.91)
    box(steel,-1.03,y,-.97,y+.26,hi+.89,hi+.944)
box(grey,-1.04,7.46,.20,7.96,z-.16,z)
box(steel,-1.08,1.95,-1.01,2.31,.03,.99)
for a in (-4.92,-2.88):
    for b in (.3,3.25,5.88):
        box(grey,a-.78,b-.40,a+.78,b+.40,z+.745,z+.784)
        for x in (a-.69,a+.69):
            for y in (b-.32,b+.32):
                box(steel,x-.024,y-.024,x+.024,y+.024,z,z+.748)
        for side in (-1,1):
            y=b+.655*side
            box(steel,a-.034,y-.038,a+.034,y+.038,z,z+.449)
            box(teal,a-.233,y-.235,a+.233,y+.235,z+.435,z+.499)
            v=y+.195*side
            box(steel,a-.215,v-.044,a+.215,v+.034,z+.491,z+.94)
for y in (-1.1,.65,2.4,4.15,5.9,7.62):
    box(charcoal,-6.45,y-.102,-1.98,y+.098,-.55,-.35)
for y in (-.88,2.05,4.95,7.50):
    box(charcoal,-4.93,y-.75,-4.52,y+.75,-.79,-.51)
    box(lens,-4.88,y-.61,-4.57,y+.61,-.807,-.790)
    light=bpy.data.lights.new("PGSC study pendant","AREA")
    light.energy,light.shape,light.size,light.size_y=135,"RECTANGLE",.31,1.22
    obj=bpy.data.objects.new(light.name,light)
    lower.objects.link(obj)
    obj.parent=root
    obj.location=(-4.72,y,-.820)
box(oak,-2.092,-1.40,-2.057,-.51,z,z+2.12)
box(gold,-5.95,-1.796,-3.03,-1.766,z+1.86,z+2.12)
for material in list(batches):
    emit(material.name,material)

# Lettering is portable mesh geometry. Mural wall remains plain, pending
# a source licensed for the artwork reproduction.
text=bpy.data.curves.new("PGSC Purdue basement lettering","FONT")
text.body="PURDUE"
text.size=.395
text.extrude=.017
label=bpy.data.objects.new(text.name,text)
lower.objects.link(label)
label.parent=root
label.rotation_euler=(math.pi/2,0,math.pi)
label.location=(-3.08,-1.749,z+1.94)
text.materials.append(steel)
bpy.ops.object.select_all(action="DESELECT")
label.select_set(True)
bpy.context.view_layer.objects.active=label
bpy.ops.object.convert(target="MESH")
bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=True)
report={"base_sha256":expected,"asset_sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
        "study_room_dimensions_m":[4.48,9.75],"floor_z_m":z,
        "stair_treads":20,"datum_is_estimate":True}
(output.parent/"build_report.json").write_text(json.dumps(report,indent=2)+"\n")
