"""Open the saved University Church asset and produce a technical report and exact renders."""
from collections import Counter
import hashlib
import json
import math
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
def seat_centers(obj, material, height):
    return [tuple(obj.matrix_world @ polygon.center) for polygon in obj.data.polygons
            if obj.data.materials[polygon.material_index].name == material
            and polygon.normal.z > .999 and abs(polygon.center.z - height) < .001]

chair_obj = bpy.data.objects['UC114 | 273 fixed lecture chairs | seat']
chairs = seat_centers(chair_obj, 'UC | seat', 1.84)
tablets = seat_centers(bpy.data.objects['UC114 | 273 fixed lecture chairs | tablet'], 'UC | tablet', 2.064)
left_tablets = sum(tab[0] < min(chairs, key=lambda c: abs(c[0]-tab[0])+abs(c[1]-tab[1]))[0] for tab in tablets)
chairs_by_row = dict(sorted(Counter(round(center[1], 2) for center in chairs).items(), reverse=True))
wheel_obj = bpy.data.objects['UC114 | 5 marked wheelchair locations | blue']
wheel_borders = seat_centers(wheel_obj, 'UC | blue', 1.345)
wheel_centers = sorted({round(center[0], 2) for center in wheel_borders if abs(center[1]-12.26) < .01})

def threshold(ornament, x, ys):
    heights = []
    for y in ys:
        hit, point, _, _ = ornament.ray_cast(Vector((x,y,2.5)), Vector((0,0,-1)), distance=2.6)
        heights.append(round(point.z, 4) if hit else None)
    return heights

ornament = bpy.data.objects['Exterior | courses, sash and architectural ornament | stone']
portico_stair_samples = threshold(ornament, -18.80, [-23.45+.33*i for i in range(7)]+[-19.6])
east_stair_samples = threshold(ornament, 16.27, [-18.14+.34*i for i in range(8)])
nave = bpy.data.objects['UC_Nave_Walls']
roof_excess = []
for vertex in nave.data.vertices:
    x, y, z = nave.matrix_world @ vertex.co
    if y <= 19.081:
        continue
    limit = 13.55 - abs(x+19.08) * (13.55-10.64) / 5.407
    if z > limit+.045:
        roof_excess.append([round(value, 5) for value in (x,y,z)])

def shell_hits(names, start, end):
    start, end = Vector(start), Vector(end)
    distance = (end-start).length
    hits = {}
    for name in names:
        hit, xyz, _, _ = bpy.data.objects[name].ray_cast(start, (end-start).normalized(), distance=distance)
        hits[name] = [round(v, 3) for v in xyz] if hit else None
    return hits

junction = ('UC_Connector_Walls', 'UC_East_Walls')
connections = {
    'connector_to_east_split_level': {str(y): shell_hits(junction,(8.55,y,2.30),(10.6,y,2.30))
                                     for y in (5.5,5.8,6.1,6.4,6.7,6.9,7.2,7.8,8.4)},
    'nave_to_tower': shell_hits(('UC_Nave_Walls','UC_Tower_Walls'),(-12.1,10.54,2.30),(-9.5,10.54,2.30)),
    'tower_to_connector': shell_hits(('UC_Tower_Walls','UC_Connector_Walls'),(-8.53,8.35,1.76),(-8.53,6.89,1.76)),
}

report={
    'sha256':hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
    'blender_version':bpy.app.version_string,
    'bounds_min':[round(min(p[i] for p in pts),4) for i in range(3)],
    'bounds_max':[round(max(p[i] for p in pts),4) for i in range(3)],
    'asset_types':dict(Counter(o.type for o in asset.all_objects)),
    'collection_reachable':asset in list(scene.collection.children_recursive),
    'empty_meshes':[o.name for o in meshes if not o.data.polygons],
    'uc114_chairs_by_row':chairs_by_row,
    'uc114_row_a_positions':sorted([round(c[0],3) for c in chairs if c[1]>11.5]),
    'internal_connection_rays':connections,
    'uc114_chairs':len(chairs), 'uc114_tablet_tops':len(tablets),
    'uc114_left_handed_tablets':left_tablets, 'uc114_wheelchair_bays':wheel_centers,
    'south_portico_step_tops_m':portico_stair_samples,
    'east_entrance_step_tops_m':east_stair_samples,
    'chancel_wall_vertices_above_roof_tolerance':roof_excess,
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
      'daylight_street':((1.0,-51.0,1.65),(-11,-4,14),27,'PERSP'),
      'east_entrance':((14.50,-38.6,1.65),(16.25,-15.50,6.9),31,'PERSP'),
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
    inside=set(defs)-{'daylight_street','east_entrance','southwest','south','northwest','southeast','portico','f1_plan'}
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
