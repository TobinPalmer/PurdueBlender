"""Read-only API probe for the Matthews Hall r01 builder (express lane: name contains 'probe').
Prints node socket names and enum items used by the builder. Saves nothing."""
import bpy, json, sys

out = {}
m = bpy.data.materials.new('probe_tmp')
m.use_nodes = True
nt = m.node_tree
for t in ('ShaderNodeBump', 'ShaderNodeMix', 'ShaderNodeTexBrick', 'ShaderNodeMath', 'ShaderNodeSeparateXYZ',
          'ShaderNodeTexNoise', 'ShaderNodeValToRGB', 'ShaderNodeTexWave', 'ShaderNodeMapRange',
          'ShaderNodeBsdfPrincipled', 'ShaderNodeTexCoord', 'ShaderNodeMapping', 'ShaderNodeMixRGB',
          'ShaderNodeTexVoronoi', 'ShaderNodeCombineXYZ', 'ShaderNodeVectorMath'):
    try:
        n = nt.nodes.new(t)
        d = {'in': [f'{i}:{s.name}:{s.type}' for i, s in enumerate(n.inputs)],
             'out': [f'{i}:{s.name}:{s.type}' for i, s in enumerate(n.outputs)]}
        if t == 'ShaderNodeMix':
            d['data_type_items'] = [e.identifier for e in n.bl_rna.properties['data_type'].enum_items]
            n.data_type = 'RGBA'
            d['rgba_enabled_in'] = [f'{i}:{s.name}' for i, s in enumerate(n.inputs) if s.enabled]
            d['rgba_enabled_out'] = [f'{i}:{s.name}' for i, s in enumerate(n.outputs) if s.enabled]
        if t == 'ShaderNodeMath':
            d['ops'] = [e.identifier for e in n.bl_rna.properties['operation'].enum_items]
        if t == 'ShaderNodeTexWave':
            d['props'] = {p: [e.identifier for e in n.bl_rna.properties[p].enum_items]
                          for p in ('wave_type', 'bands_direction', 'wave_profile') if p in n.bl_rna.properties}
        out[t] = d
    except Exception as e:
        out[t] = 'ERR ' + repr(e)

me = bpy.data.meshes.new('probe_me')
ob = bpy.data.objects.new('probe_ob', me)
bpy.context.scene.collection.objects.link(ob)
mod = ob.modifiers.new('b', 'BOOLEAN')
out['boolean_solver_items'] = [e.identifier for e in mod.bl_rna.properties['solver'].enum_items]
out['boolean_props'] = [p.identifier for p in mod.bl_rna.properties]
out['blender'] = bpy.app.version_string
path = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else None
txt = json.dumps(out, indent=1)
if path:
    open(path, 'w', encoding='utf-8').write(txt)
print(txt)
