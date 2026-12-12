import bpy,json
from mathutils import Vector
col=bpy.data.collections.get('Asset_massing_twin_pines_cooperative_8f606f9');objs=list(col.all_objects);meshes=[o for o in objs if o.type=='MESH'];pts=[o.matrix_world@Vector(p) for o in meshes for p in o.bound_box]
record={'asset':bpy.data.filepath,'collection':col.name,'object_count':len(objs),'mesh_count':len(meshes),'bounds':{'min':[min(v[i] for v in pts) for i in range(3)],'max':[max(v[i] for v in pts) for i in range(3)]},'root_matrix':[list(r) for r in bpy.data.objects['AssetRoot'].matrix_world],'unparented_meshes':[o.name for o in meshes if not o.parent],'unpacked_images':[i.filepath for i in bpy.data.images if i.source=='FILE' and not i.packed_file],'render_path':bpy.context.scene.render.filepath}
open('/tmp/purdue-five/60/review_r01/geometry.json','w').write(json.dumps(record,indent=2))
