"""Place the Fairway addition trial alongside the retained approved library."""
from pathlib import Path
import hashlib
import json
import math

import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

WORK=Path(__file__).parent
ROOT=WORK.parents[1]
data=json.loads((WORK/"fairway-junction-proposal.json").read_text())
with Path(bpy.data.filepath).open("rb") as source:
    assert hashlib.file_digest(source,"sha256").hexdigest()==data["baseline_sha256"]
status=json.loads((WORK.parent/"master_10of10_20261211/graded-verified.json").read_text())
old=bpy.data.collections[status["buildings"]["206"]["collection"]]
assert old.library and not old.is_missing
assert old in bpy.context.scene.collection.children_recursive[:]
source=Path(bpy.path.abspath(old.library.filepath))
with source.open("rb") as file:
    assert hashlib.file_digest(file,"sha256").hexdigest()==status["buildings"]["206"]["sha256"]
scene=bpy.context.scene
addition=bpy.data.collections.new("MasterOverride_Fairway_Addition_Trial")
scene.collection.children.link(addition)
addition["placement_rank"]=206
addition["source_plan"]=data["source_plan"]
addition["trial_scope"]=data["limits"]
addition["junction_scope"]="New shared wall omitted. Existing masonry retained. New roof fitted along the edge of retained roof; internal connecting opening and actual valley flashing are unverified."

def mat(name,color,roughness):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1)
    p.inputs["Roughness"].default_value=roughness
    return m

foundation=mat("Fairway Trial Limestone Base",(.43,.39,.32),.87)
brick=mat("Fairway Trial Brick",(.37,.172,.099),.82)
trim=mat("Fairway Trial White Trim",(.77,.76,.70),.60)
roof=mat("Fairway Trial Charcoal Shingles",(.15,.16,.17),.92)
glazing=mat("Fairway Trial Glazing",(.105,.16,.19),.27)

def make(name,vertices,faces,materials,indices=None):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(vertices,[],faces)
    for material in materials:
        mesh.materials.append(material)
    if indices is not None:
        mesh.polygons.foreach_set("material_index",indices)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    addition.objects.link(obj)
    return obj

outline=data["wall_outlines_m"]
# Face normals should point away from the courtyard/building center.
if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(outline,outline[1:]+outline[:1]))<0:
    outline.reverse()
vertices=[]
faces=[]
indices=[]

def quad(coords,material):
    start=len(vertices)
    vertices.extend(coords)
    faces.append(tuple(range(start,start+4)))
    indices.append(material)

def cap(z,reverse):
    middle=[Vector((x,y,z)) for x,y in outline]
    for tri in tessellate_polygon([middle]):
        start=len(vertices)
        vertices.extend(tuple(middle[i]) for i in tri)
        face=[start,start+1,start+2]
        if reverse:
            face.reverse()
        faces.append(face)
        indices.append(0)

attachment=[Vector(entry["target_xy_m"]) for entry in data["retained_shell_join"]]

def is_attachment(a,b):
    return all(min((Vector(p)-end).length for end in attachment)<.001 for p in (a,b))

z_tracks=(0.0,3.15,3.25,6.30,6.41,9.18,9.25)
bands=(0,2,1,2,1,2)
for a,b in zip(outline,outline[1:]+outline[:1]):
    if is_attachment(a,b):
        continue
    for lo,hi,which in zip(z_tracks,z_tracks[1:],bands):
        quad([(*a,lo),(*b,lo),(*b,hi),(*a,hi)],which)
cap(0,True)
cap(9.25,False)
make("Fairway_Addition_Trial_Exterior_Shell",vertices,faces,(foundation,brick,trim),indices)
make("Fairway_Addition_Trial_Hipped_Roof",data["roof"]["vertices"],data["roof"]["faces"],(roof,))

# Show the scale and spacing of the two upper window bands in the owner
# render. The exact opening schedule remains provisional. Keep the attachment
# edge blank where it meets the retained building.
vertices.clear()
faces.clear()
indices.clear()
for a,b in zip(outline,outline[1:]+outline[:1]):
    u,v=Vector(a),Vector(b)
    if is_attachment(a,b):
        continue
    direction=(v-u).normalized()
    normal=Vector((direction.y,-direction.x))*.018
    length=(v-u).length
    count=max(1,math.floor(length/3.2))
    for n in range(count):
        center=u+direction*((n+.5)*length/count)
        for z in (4.65,7.78):
            for w,h,material,position in ((.93,.67,0,center+normal),(.85,.59,1,center+normal*1.5)):
                p=position-direction*w
                q=position+direction*w
                quad([(*p,z-h),(*q,z-h),(*q,z+h),(*p,z+h)],material)
make("Fairway_Addition_Trial_Window_Bands",vertices,faces,(trim,glazing),indices)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=ROOT/"purdue_campus_master_bottom10_fairway_junction_stage.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
