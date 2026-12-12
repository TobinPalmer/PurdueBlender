import bpy

for o in bpy.data.objects:
    if o.type == "CAMERA" or any(
        s in o.name
        for s in [
            "Gatewood_brick_gw",
            "Gatewood_precast_buff",
            "Atrium_ceil",
            "Atrium",
            "Heavilon",
        ]
    ):
        pts = (
            [o.matrix_world @ v.co for v in o.data.vertices] if o.type == "MESH" else []
        )
        if pts:
            print(
                o.name,
                [
                    (round(min(v[i] for v in pts), 1), round(max(v[i] for v in pts), 1))
                    for i in range(3)
                ],
            )
        else:
            print(o.name, o.type, tuple(o.location))
