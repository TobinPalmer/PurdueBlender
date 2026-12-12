"""Locally revise Fairway's obsolete eave where it enters the addition."""
import hashlib
import json
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

W=Path(__file__).parent
ROOT=W.parents[1]
plan=json.loads((W/"fairway-fascia-proposal.json").read_text())
with open(bpy.data.filepath,"rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()==plan["parent_sha256"]
scene=bpy.context.scene
record=json.loads((W/"fairway-junction-verified.json").read_text())["buildings"]["206"]
source=bpy.data.collections[record["collection"]]
old=source.objects["FCH_Exterior_Trim_Porches"]
assert old.parent in source.all_objects[:] and not old.modifiers
parent=next(c for c in [scene.collection,*scene.collection.children_recursive] if source.name in c.children)
override=bpy.data.collections.new("MasterOverride_Fairway_Retained_House")
override["approved_source_sha256"]=record["sha256"]
override["approved_source_file"]=record["library"]
parent.children.link(override)
for obj in source.all_objects:
    if obj!=old:
        override.objects.link(obj)
new=old.copy()
new.data=old.data.copy()
new.name="Fairway_Retained_Trim_Reconciled"
new["source_component"]=old.name
override.objects.link(new)
bmesh_data=bmesh.new()
bmesh_data.from_mesh(new.data)
bmesh_data.faces.ensure_lookup_table()
material_index=next(i for i,m in enumerate(new.data.materials) if m.name=="Ext_White_Trim")
remove=[bmesh_data.faces[i] for change in plan["approved_trim_components"] for i in change["original_faces"]]
assert all(f.material_index==material_index for f in remove)
bmesh.ops.delete(bmesh_data,geom=remove,context="FACES")
inv=old.matrix_world.inverted()
for change in plan["approved_trim_components"]:
    floor,top=change["retained_elevations_m"]
    for polygon in change["remaining_outlines"]:
        if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(polygon,polygon[1:]+polygon[:1]))<0:
            polygon.reverse()
        caps=[[Vector((x,y,z)) for x,y in polygon] for z in (floor,top)]
        low,high=[[bmesh_data.verts.new(inv @ v) for v in cap] for cap in caps]
        for i in range(len(polygon)):
            k=(i+1)%len(polygon)
            bmesh_data.faces.new([low[i],low[k],high[k],high[i]]).material_index=material_index
        for cap,vs in zip(caps,(low,high)):
            for tr in tessellate_polygon([cap]):
                vertex_order=tr[::-1] if vs is low else tr
                bmesh_data.faces.new([vs[i] for i in vertex_order]).material_index=material_index
bmesh_data.to_mesh(new.data)
bmesh_data.free()
new.data.update()
parent.children.unlink(source)
roof=scene.objects["Fairway_Addition_Trial_Hipped_Roof"]
for poly in roof.data.polygons:
    poly.use_smooth=True
roof.data.set_sharp_from_angle(angle=.36)
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
out=ROOT/"purdue_campus_master_bottom10_fairway_fascia_stage.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out),relative_remap=False)
