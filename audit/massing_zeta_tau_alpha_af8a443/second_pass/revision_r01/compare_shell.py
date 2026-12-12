import bpy, json, sys

baseline, candidate, output = sys.argv[sys.argv.index("--") + 1 :]


def inspect(name):
    bpy.ops.wm.open_mainfile(filepath=name)
    o = bpy.data.objects["ZTA_Continuous_Red_Brick_Exterior_Shell"]
    c = bpy.data.collections["Asset_massing_zeta_tau_alpha_af8a443"]
    v = {
        "matrix": [list(row) for row in o.matrix_world],
        "verts": [list(x.co) for x in o.data.vertices],
        "faces": [list(p.vertices) for p in o.data.polygons],
        "collection_offset": list(c.instance_offset),
    }
    return v


b = inspect(baseline)
a = inspect(candidate)
with open(output, "w") as f:
    json.dump(
        {
            "baseline_candidate_shell_and_collection_offset_identical": a == b,
            "shell_vertex_count": len(a["verts"]),
            "shell_face_count": len(a["faces"]),
            "matrix": a["matrix"],
            "collection_offset": a["collection_offset"],
            "fonts": [
                {"name": x.name, "filepath": x.filepath, "packed": bool(x.packed_file)}
                for x in bpy.data.fonts
            ],
            "external_libraries": [x.filepath for x in bpy.data.libraries],
        },
        f,
        indent=2,
    )
