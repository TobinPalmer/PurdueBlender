import bpy,collections
for ob in bpy.data.objects:
 if ob.name.startswith('SiteGround_'):
  print('SITE_MATERIAL_COUNT',ob.name,[(ob.data.materials[i].name,n) for i,n in collections.Counter(p.material_index for p in ob.data.polygons).items()],flush=True)
