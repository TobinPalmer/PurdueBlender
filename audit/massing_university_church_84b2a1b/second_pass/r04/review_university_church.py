"""Open the saved University Church asset and produce a technical report and exact renders."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import bmesh
import bpy
from mathutils import Vector

args=sys.argv[sys.argv.index('--')+1:]
out=Path(args[0])
views=args[1:]
out.mkdir(parents=True,exist_ok=True)
scene=bpy.context.scene
asset=bpy.data.collections['Asset_massing_university_church_84b2a1b']
root=next(o for o in asset.all_objects if o.name.startswith('AssetRoot'))
meshes=[o for o in asset.all_objects if o.type=='MESH']
pts=[o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
walls={}
for name in ('Nave','Connector','East','Tower','Portico_Pediment'):
    ob=bpy.data.objects['UC_'+name+('_Walls' if name!='Portico_Pediment' else '')]
    bm=bmesh.new()
    bm.from_mesh(ob.data)
    walls[name]=sum(not e.is_manifold for e in bm.edges)
    bm.free()
report={
    'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    'blender_version':bpy.app.version_string,
    'bounds_min':[round(min(p[i] for p in pts),4) for i in range(3)],
    'bounds_max':[round(max(p[i] for p in pts),4) for i in range(3)],
    'asset_types':dict(Counter(o.type for o in asset.all_objects)),
    'root_identity':all(abs(root.matrix_world[i][j]-float(i==j))<1e-6 for i in range(4) for j in range(4)),
    'nonmanifold_shell_edges':walls,
    'interior_collections':sorted(c.name for c in bpy.data.collections['Interior_University_Church'].children),
    'hidden_asset_objects':[o.name for o in asset.all_objects if o.hide_render or o.hide_viewport],
    'nonparented_asset_meshes':[o.name for o in meshes if o.parent != root],
    'external_libraries':[lib.filepath for lib in bpy.data.libraries],
    'external_images':[i.filepath for i in bpy.data.images if i.filepath and i.source=='FILE' and not i.packed_file],
}
(out/'fresh_open.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
assert report['root_identity']
assert report['bounds_min'][2] >= -.001
assert not report['hidden_asset_objects'] and not report['nonparented_asset_meshes']
assert not report['external_libraries'] and not report['external_images']

if views:
    world=bpy.data.worlds.new('Review daylight')
    world.use_nodes=True
    world.node_tree.nodes.get('Background').inputs[0].default_value=(.67,.75,.85,1)
    world.node_tree.nodes.get('Background').inputs[1].default_value=.63
    scene.world=world
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=15
    scene.cycles.use_denoising=True
    scene.cycles.max_bounces=7
    scene.render.resolution_x=900
    scene.render.resolution_y=670
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='JPEG'
    scene.render.image_settings.quality=94
    scene.view_settings.view_transform='AgX'
    scene.view_settings.exposure=.13
    cam=bpy.data.objects.new('Review camera',bpy.data.cameras.new('Review camera'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.clip_start=.018
    for o in scene.objects:
        if o.type in {'LIGHT','MESH'} and o.name not in asset.all_objects:
            o.hide_render=True
    def light(name,position,energy,color,size,target=None):
        data=bpy.data.lights.new(name,'AREA' if target else 'SUN')
        data.color=color
        data.energy=energy
        ob=bpy.data.objects.new(name,data)
        scene.collection.objects.link(ob)
        ob.location=position
        if target:
            data.shape='DISK'
            data.size=size
            ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
        return ob
    sun=light('Review sun',(0,0,0),2.5,(1,.92,.79),None)
    sun.data.angle=.16
    sun.rotation_euler=(.54,-.41,-.56)
    interior_lights=[
        light('Sanctuary bounced daylight',(x,y,8.62),520,(1,.94,.85),4.9,(x,y,2.5))
        for x in (-23.2,-14.8) for y in (-7,2,10)
    ]
    interior_lights.extend([
        light('Gallery bounced daylight',(-19,-13.2,5.65),510,(1,.96,.92),4.1,(-19,-13.2,1.4)),
        light('Chancel bounced daylight',(-19,17.4,8.9),700,(1,.90,.76),4.2,(-19,19,1.9)),
        light('Parlor bounced daylight',(-.5,10.7,3.4),285,(1,.90,.79),3.2,(-.5,14.6,1.25)),
        light('Chapel bounced daylight',(13.6,-2.3,4.78),450,(.92,.97,1),3.1,(12.2,-1.1,2.0)),
        light('Palladian bounced daylight',(16.3,-12.8,8.95),440,(.95,.96,1),4,(16.3,-15,7)),
    ])
    bpy.ops.mesh.primitive_plane_add(size=180,location=(0,0,-.014))
    ground=bpy.context.object
    ground.name='Review neutral grade'
    ground.data.materials.append(bpy.data.materials.new('Review grade'))
    ground.data.materials[0].diffuse_color=(.24,.265,.23,1)
    defs={
      'southwest':((-55,-74,25),(-3,-2,13.3),68,'ORTHO'),
      'south':((0,-78,14),(0,-1,14),60,'ORTHO'),
      'northwest':((-63,56,26),(-3,1,14),64,'ORTHO'),
      'southeast':((69,-64,27),(1,0,13),63,'ORTHO'),
      'portico':((-34,-39,6),(-19,-18,7.9),29,'PERSP'),
      'uc114_front':((-19.00,-10.36,4.45),(-18.99,14.6,5.8),26,'PERSP'),
      'uc114_gallery':((-18.32,11.92,4.71),(-19.1,-10.91,6.02),25,'PERSP'),
      'chancel':((-18.83,18.03,3.62),(-19.1,20.86,5.8),17,'PERSP'),
      'parlor':((-3.6,8.78,2.04),(-.51,13.74,1.72),20,'PERSP'),
      'east_chapel':((13.71,-7.85,3.43),(12.95,4.59,2.84),23,'PERSP'),
      'palladian_hall':((16.27,-9.26,7.13),(16.26,-15.22,8.35),22,'PERSP'),
      'f1_plan':((-2.13,0.09,94),(-2.13,0.0,0),57,'ORTHO'),
    }
    inside=set(defs)-{'southwest','south','northwest','southeast','portico','f1_plan'}
    top=[o for c in bpy.data.collections['Interior_University_Church'].children
         if c.name.startswith(('UC F2','UC gallery','UC ceiling')) for o in c.all_objects]
    for name in views:
        a,b,lens,mode=defs[name]
        cam.location=a
        cam.rotation_euler=(Vector(b)-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.type=mode
        cam.data.lens=lens
        cam.data.ortho_scale=lens
        ground.hide_render=name in inside or name=='f1_plan'
        for ob in interior_lights:ob.hide_render=name not in inside
        for ob in asset.objects:
            if ob.type=='MESH':ob.hide_render=name=='f1_plan'
        for ob in top:ob.hide_render=name=='f1_plan'
        scene.render.filepath=str(out/(name+'.jpg'))
        bpy.ops.render.render(write_still=True)
