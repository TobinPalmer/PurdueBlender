"""Lambert Fieldhouse: gold "HOME OF THE PURDUE BOILERMAKERS" on the balcony
fascia, as in Purdue Athletics' indoor track photo.
  blender -b modular/buildings/lambert_fieldhouse.blend --python modular/buildings/patch_lambert_fieldhouse_fascia.py
"""
import bpy, math

if "LAMB_Fascia_Lettering" not in bpy.data.objects:
    coll = bpy.data.objects["LAMB_Fieldhouse_Trusses_Track"].users_collection[0]

    def material(name, rgb):
        m = bpy.data.materials.new(name); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*rgb, 1); b.inputs["Roughness"].default_value = 0.6
        m.diffuse_color = (*rgb, 1)
        return m

    white = bpy.data.materials["LAMB_Paint_White"]
    gold = material("LAMB_Fascia_Gold", (0.25, 0.12, 0.008))

    # board across the front of the south-west balcony section (x -33.48..-4.98, front y 2.21)
    x0, x1, y0, y1, z0, z1 = -33.48, -4.98, 2.21, 2.27, 2.70, 3.56
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new("LAMB_Fascia_Board"); me.from_pydata(v, [], f); me.materials.append(white)
    coll.objects.link(bpy.data.objects.new("LAMB_Fascia_Board", me))

    cu = bpy.data.curves.new("fascia_text", "FONT")
    cu.body = "HOME OF THE PURDUE BOILERMAKERS"; cu.size = 0.98; cu.space_character = 1.18
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.offset = 0.024
    tmp = bpy.data.objects.new("fascia_text", cu); coll.objects.link(tmp)
    dg = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    mesh.materials.clear(); mesh.materials.append(gold)
    o = bpy.data.objects.new("LAMB_Fascia_Lettering", mesh); coll.objects.link(o)
    o.location = ((x0 + x1) / 2, y1 + 0.005, (z0 + z1) / 2)
    o.rotation_euler = (math.pi / 2, 0, math.pi)
    bpy.ops.wm.save_mainfile(compress=True)
