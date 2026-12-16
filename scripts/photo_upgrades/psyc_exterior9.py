"""Apply to PSYC dbff957d with Blender 5.3.1. Pass the output path after --."""
import hashlib
from pathlib import Path
import sys

import bpy
from mathutils import Vector

assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest().startswith("dbff957d37c0743c")
glass = bpy.data.materials["PSYC upper solar glazing"]
nodes = glass.node_tree.nodes
shader = nodes["Principled BSDF"]
ramp = nodes["Color Ramp"].color_ramp
# Cool reflected sky on the upper ribbon, with the bronze perimeter left intact.
for stop, pos, color in zip(ramp.elements, (.28, .72), ((.055,.09,.115,1),(.29,.46,.65,1))):
    stop.position = pos
    stop.color = color
nodes["Noise Texture"].inputs["Scale"].default_value = .48
nodes["Map Range"].inputs["To Min"].default_value = .055
nodes["Map Range"].inputs["To Max"].default_value = .15
shader.inputs["Transmission Weight"].default_value = .18
glass.diffuse_color = (.14,.25,.35,1)

# The upper storey sees more sky above the tree canopy.
height = nodes.new("ShaderNodeSeparateXYZ")
geo = nodes.new("ShaderNodeNewGeometry")
sky = nodes.new("ShaderNodeMapRange")
sky.inputs["From Min"].default_value = 6.5
sky.inputs["From Max"].default_value = 9.2
sky.inputs["To Max"].default_value = .64
tint = nodes.new("ShaderNodeMixRGB")
tint.inputs[2].default_value = (.52,.68,.91,1)
link = glass.node_tree.links.new
link(geo.outputs["Position"], height.inputs[0])
link(height.outputs["Z"], sky.inputs["Value"])
link(sky.outputs["Result"], tint.inputs[0])
link(nodes["Color Ramp"].outputs[0], tint.inputs[1])
link(tint.outputs[0], shader.inputs["Base Color"])
shader.inputs["Metallic"].default_value = .12

precast = bpy.data.materials["PSYC_SP_Precast"]
tree = precast.node_tree
nodes = tree.nodes
# Combine millimetre aggregate with larger variations in the cement matrix.
noise = nodes["Noise Texture.002"]
noise.inputs["Scale"].default_value = 105
noise.inputs["Detail"].default_value = 2.2
for stop, pos, color in zip(nodes["Color Ramp.001"].color_ramp.elements,
                            (.40,.61), ((.32,.284,.258,1),(.73,.70,.66,1))):
    stop.position = pos
    stop.color = color
coarse = nodes["Noise Texture"]
coarse.inputs["Scale"].default_value = 1.15
mix = nodes.new("ShaderNodeMixRGB")
mix.label = "Panel mottling over exposed aggregate"
mix.blend_type = 'MULTIPLY'
mix.inputs[0].default_value = .23
tree.links.new(nodes["Color Ramp.001"].outputs[0], mix.inputs[1])
tree.links.new(coarse.outputs[0], mix.inputs[2])
tree.links.new(mix.outputs[0], nodes["Principled BSDF"].inputs["Base Color"])
nodes["Bump.001"].inputs["Strength"].default_value = .24

# Folded metal pan over the raised 240 mm curb, aligned to each opening.
verts, faces = [], []
for part in ("Base", "Stem"):
    obj = bpy.data.objects[f"PSYC_{part}_Upper_Glass"]
    for i in range(0, len(obj.data.vertices), 8):
        points = [obj.matrix_world @ v.co for v in obj.data.vertices[i:i+8]]
        center = sum(points, Vector()) / 8
        tangent = max((p - points[0] for p in points[1:4]), key=lambda v:v.xy.length)
        tangent.z = 0
        width = tangent.length
        assert .5 < width < .9
        tangent.normalize()
        out = Vector((tangent.y,-tangent.x,0))
        if out.dot(center - Vector((11,10,0) if part == "Base" else (-8,-14,0))) < 0:
            out.negate()
        tangent = Vector((-out.y,out.x,0))
        center.z = min(p.z for p in points) + .24
        profile = [(.052,.05),(.06,.05),(.06,.034),(.431,-.185),(.431,-.201),
                   (.425,-.201),(.425,-.19),(.052,.026)]
        n = len(profile)
        start = len(verts)
        for sign in (-1,1):
            for depth, z in profile:
                verts.append(center + tangent*sign*(width/2-.013) + out*depth + Vector((0,0,z)))
        faces.extend([tuple(start+j for j in range(n)),tuple(start+n+j for j in reversed(range(n)))])
        for j in range(n):
            a,b = start+j,start+(j+1)%n
            faces.append((a,a+n,b+n,b))
mesh = bpy.data.meshes.new("PSYC upper sill sections")
mesh.from_pydata(verts, [], faces)
mesh.update()
assert not mesh.validate()
metal = bpy.data.materials.new("PSYC satin sill flashing")
metal.diffuse_color = (.52,.49,.44,1)
metal.use_nodes = True
bs = metal.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = metal.diffuse_color
bs.inputs["Metallic"].default_value = .21
bs.inputs["Roughness"].default_value = .23
mesh.materials.append(metal)
obj = bpy.data.objects.new("PSYC upper recessed window pans", mesh)
bpy.data.collections["Asset_psychological_sciences"].objects.link(obj)
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(Path(sys.argv[-1]).resolve()),compress=True)
