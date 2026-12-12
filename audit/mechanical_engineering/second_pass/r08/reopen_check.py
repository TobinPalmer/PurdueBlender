import bpy,json
c=bpy.data.collections['Asset_mechanical_engineering']
objects=list(c.all_objects)
r={'version':bpy.app.version_string,'collection':c.name,'objects':len(objects),'meshes':sum(o.type=='MESH' for o in objects),'roots':[{'name':o.name,'matrix':[list(row) for row in o.matrix_world]} for o in objects if o.parent is None],'libraries':[x.filepath for x in bpy.data.libraries],'external_images':[{'name':i.name,'path':i.filepath} for i in bpy.data.images if i.source=='FILE' and not i.packed_file and i.filepath], 'materials':{n:bpy.data.objects[n].data.materials[0].name for n in ['ME_SP_Interior_Gatewood_Atrium_ceil_bar','ME_SP_Interior_Gatewood_Atrium_ceil_g3','ME_SP_Gatewood_precast_buff','ME_SP_Gatewood_brick_gw']}}
print(json.dumps(r))
