"""Blender -b --factory-startup --disable-autoexec -P this.py -- INPUT.blend OUTPUT.blend"""
from pathlib import Path
import hashlib
import re
import sys

import bmesh
import bpy
from mathutils import Vector


def casting(obj):
    """Add companion beads to the outer shoulder, keeping the original inner shell."""
    mesh = obj.data
    assert mesh.users == 1 and not mesh.shape_keys
    center = sum((Vector(p) for p in obj.bound_box), Vector()) / 8
    height = obj.dimensions.z
    bottom = center.z - height / 2
    radius = obj.dimensions.x / 2
    bm = bmesh.new()
    bm.from_mesh(mesh)
    assert all(e.is_manifold for e in bm.edges)
    # Relative stations are estimates from the Purdue Alumnus photograph.
    # Use existing profile boundaries so each new bead is continuous with the bell.
    for lo, hi in ((.711, .761), (.784, .836)):
        def station(v):
            return (v.co.z - bottom) / height

        edges = [e for e in bm.edges
                 if all((v.co - center).xy.length > .56 * radius for v in e.verts)
                 and all(abs(a-b) < .0001 for a, b in
                         zip(sorted(station(v) for v in e.verts), (lo, hi)))]
        assert len(edges) == 112, (obj.name, len(edges))
        result = bmesh.ops.subdivide_edges(bm, edges=edges, cuts=7, use_grid_fill=True)
        added = {v for v in result['geom_inner'] if isinstance(v, bmesh.types.BMVert)}
        assert len(added) == 7 * len(edges), len(added)
        for v in added:
            step = round(8 * (station(v) - lo) / (hi - lo))
            relief = (0, 0, .001, .007, .009, .007, .001, 0, 0)[step]
            radial = v.co - center
            radial.z = 0
            v.co += radial.normalized() * radius * relief
    bm.normal_update()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(f.calc_area() > 1e-10 for f in bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    assert not mesh.validate()


def granite():
    """Combine the existing stone texture with finer speckling and a weathered toe."""
    mat = bpy.data.materials['Bell_Dark_Granite_Plinth']
    assert all(o.name.startswith('Base_Granite_Plinth_') for o in bpy.context.scene.objects
               if any(slot.material == mat for slot in o.material_slots))
    tree = mat.node_tree
    nodes, link = tree.nodes, tree.links.new
    base = nodes['Principled BSDF'].inputs['Base Color']
    old = base.links[0].from_socket
    xyz = nodes.new('ShaderNodeSeparateXYZ')
    xyz.location = (-760, -740)
    coord = nodes['Texture Coordinate']
    link(coord.outputs['Generated'], xyz.inputs[0])
    falloff = nodes.new('ShaderNodeMapRange')
    falloff.location = (-525, -740)
    link(xyz.outputs['Z'], falloff.inputs['Value'])
    falloff.inputs['To Max'].default_value = 1.0
    falloff.inputs['To Min'].default_value = .68
    falloff.inputs['From Max'].default_value = .26
    noise = nodes.new('ShaderNodeTexNoise')
    noise.location = (-770, -1120)
    link(coord.outputs['Object'], noise.inputs['Vector'])
    noise.inputs['Scale'].default_value = 145
    noise.inputs['Detail'].default_value = 2
    flecks = nodes.new('ShaderNodeValToRGB')
    flecks.location = (-500, -1120)
    link(noise.outputs['Fac'], flecks.inputs[0])
    for elem, pos, value in zip(flecks.color_ramp.elements, (.32, .68), (.36, 1.55)):
        elem.position = pos
        elem.color = (value, value, value, 1)
    for j, factor in enumerate((falloff.outputs[0], flecks.outputs[0])):
        mix = nodes.new('ShaderNodeMixRGB')
        mix.location = (-180 + j * 185, -750)
        mix.blend_type = 'MULTIPLY'
        mix.inputs[0].default_value = 1
        link(old, mix.inputs[1])
        link(factor, mix.inputs[2])
        old = mix.outputs[0]
    link(old, base)


source, target = map(Path, sys.argv[sys.argv.index('--')+1:])
assert source.resolve() != target.resolve()
assert hashlib.sha256(source.read_bytes()).hexdigest() == '13f52ccb99ff2e040a3e768176e46d30e2579b468d2b06b96aac418f0bad79a6'
bpy.ops.wm.open_mainfile(filepath=str(source.resolve()), load_ui=False, use_scripts=False)
bells = [o for o in bpy.context.scene.objects if re.fullmatch(r'Heavilon_Bell_\d_\d+lb', o.name)]
assert len(bells) == 4
for bell in bells:
    casting(bell)
granite()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(target.resolve()), compress=True)
