import bpy, json

mats = sorted([m for m in bpy.data.materials if not m.library], key=lambda x: x.name)
marked = [m.name for m in mats if getattr(m, "asset_data", None) is not None]
unmarked = [m.name for m in mats if getattr(m, "asset_data", None) is None]
imgs = [i for i in bpy.data.images if i.name not in ("Render Result", "Viewer Node") and i.source != "GENERATED"]
unpacked = [i.name for i in imgs if i.packed_file is None]
req_props = ("coordinate_space", "meter_scale", "category", "provenance", "license", "roughness_range")
prop_issues = []

print(f"SUMMARY total_mats={len(mats)} marked={len(marked)} unmarked={len(unmarked)} imgs={len(imgs)} unpacked={len(unpacked)}")
if unmarked:
    print("UNMARKED:", unmarked)
if unpacked:
    print("UNPACKED:", unpacked)

for m in mats:
    missing = [p for p in req_props if p not in m.keys()]
    if missing:
        prop_issues.append((m.name, missing))
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None) if nt else None
    rough = bsdf.inputs["Roughness"].default_value if bsdf else None
    rough_linked = bsdf.inputs["Roughness"].is_linked if bsdf else False
    metal = bsdf.inputs["Metallic"].default_value if bsdf else None
    spec = bsdf.inputs["Specular IOR Level"].default_value if (bsdf and "Specular IOR Level" in bsdf.inputs) else None
    bump_nodes = [n for n in nt.nodes if n.type == "BUMP"] if nt else []
    bumps = [(round(b.inputs["Strength"].default_value, 3), round(b.inputs["Distance"].default_value, 4)) for b in bump_nodes]
    coord_outs = sorted(set(l.from_socket.name for l in nt.links if l.from_node.type == "TEX_COORD")) if nt else []
    img_nodes = [n.image.name for n in nt.nodes if n.type == "TEX_IMAGE" and n.image] if nt else []
    print(f"{m.name:34s} coords={str(coord_outs):22s} scale={str(m.get('meter_scale')):6s} rough_prop={str(m.get('roughness_range')):14s} r_val={round(rough,2) if rough is not None else None} r_lnk={str(rough_linked):5s} metal={round(metal,2) if metal is not None else None} spec={round(spec,2) if spec is not None else None} bumps={bumps} imgs={len(img_nodes)}")

if prop_issues:
    print("PROP_ISSUES:", prop_issues)
