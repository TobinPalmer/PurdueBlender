"""Lawson Hall brick: horizontal courses and red-brown colour, matched to the
Gibraltar Design SE photo. Run after any rebuild:
  blender -b modular/buildings/lawson_hall.blend --python modular/buildings/patch_lawson_hall_brick.py
"""
import bpy

m = bpy.data.materials["LWSN_SP_Brick"]
nt = m.node_tree
b, mx, noise = (nt.nodes[n] for n in ("Brick Texture", "Mix", "Noise Texture"))
b.inputs["Color1"].default_value = (0.175, 0.043, 0.027, 1)
b.inputs["Color2"].default_value = (0.115, 0.030, 0.020, 1)
b.inputs["Mortar"].default_value = (0.36, 0.30, 0.25, 1)
m.diffuse_color = (0.175, 0.043, 0.027, 1)

mx.blend_type = "OVERLAY"
sock = [i for i in mx.inputs if i.name == "B" and i.type == "RGBA"][0]
for link in list(sock.links):
    nt.links.remove(link)
nt.links.new(noise.outputs["Fac"], sock)

if "brick_uz" not in nt.nodes:  # u = x + y, v = z, so courses are level on every wall
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    com = nt.nodes.new("ShaderNodeCombineXYZ")
    com.name = "brick_uz"
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], add.inputs[0])
    nt.links.new(sep.outputs["Y"], add.inputs[1])
    nt.links.new(add.outputs[0], com.inputs["X"])
    nt.links.new(sep.outputs["Z"], com.inputs["Y"])
    nt.links.new(com.outputs[0], b.inputs["Vector"])

bpy.ops.wm.save_mainfile(compress=True)
