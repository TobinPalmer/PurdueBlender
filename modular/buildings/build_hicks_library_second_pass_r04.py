"""Patch the exact reviewed Hicks r03 asset. Run Blender with r03 open.

    blender -b r03.blend --python build_hicks_library_second_pass_r04.py -- r04.blend build_log.json
"""
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_hicks_library_exterior_r04 as ex
import build_hicks_library_sp_geo_r03 as geo
import build_hicks_library_sp_mats_r03 as mats


BASE_SHA = "4baa83081fa49493ecbef387f492ee957ddf61b43449d771534745949f0d5cfd"
ROOT = bpy.data.objects["AssetRoot_hicks_library"]
ASSET = bpy.data.collections["Asset_hicks_library"]
FFL, GROUND = .03, -5.304
MID = (FFL + GROUND) / 2
WEST, EAST = -8.567, 8.503
WEST_BRIDGE, EAST_BRIDGE = -2.10, 2.05
STAIR_SOUTH, STAIR_NORTH = .35, 5.58
ELEVATOR_NORTH = -2.42
box = geo.box


def mesh(name):
    return geo.MB("HIKS_R04_" + name)


def label(name, body, point, across, size, material, collection):
    font = bpy.data.curves.new(name, "FONT")
    font.body = body
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.size = size
    font.space_line = .86
    text = bpy.data.objects.new(name, font)
    collection.objects.link(text)
    dg = bpy.context.evaluated_depsgraph_get()
    grid = bpy.data.meshes.new_from_object(text.evaluated_get(dg))
    bpy.data.objects.remove(text, do_unlink=True)
    bpy.data.curves.remove(font)
    object_ = bpy.data.objects.new(name, grid)
    collection.objects.link(object_)
    grid.materials.append(material)
    right, up = Vector(across), Vector((0, 0, 1))
    rotation = Matrix((right, up, right.cross(up))).transposed().to_4x4()
    object_.parent = ROOT
    object_.location = geo.rot3(point)
    object_.rotation_euler = (Matrix.Rotation(geo.TH, 4, "Z") @ rotation).to_euler()


def exterior(materials, log):
    pieces = [geo.MB("HIKS_SP_" + suffix) for suffix in (
        "Brick_Walls", "Storefront_Frames", "Storefront_Glass", "Recess_Soffits",
        "Berm_Pavers", "Berm_Hip_Bands", "Berm_Toe_Curbs", "Berm_Cheek_Walls",
        "Berm_Hip_Stones", "Brick_Details")]
    walls, frames, glass, soffit, pavers, hip, curb, cheek, stone, details = pieces
    bulkheads = geo.MB("HIKS_SP_Lobby_Bulkheads")
    ex.build_walls(materials, walls)
    ex.build_recess(materials, walls, frames, glass, soffit, bulkheads)
    ex.build_slots(materials, walls, frames, glass, bulkheads)
    ex.build_berms(materials, pavers, hip, curb, cheek, stone, log["berms"])
    log["brick_details"] = ex.build_details(materials, details)
    log["storefront_layout"] = ex.SF
    coll = bpy.data.collections["HIKS_SP_Exterior"]
    for piece in pieces:
        piece.build(coll, ROOT, log["created"])
    bulkheads.build(bpy.data.collections["HIKS_SP_GlazingSupport"], ROOT, log["created"])
    white = materials["signwhite"]
    label("HIKS_R04_East_Door_Identification", "Hicks\nUndergraduate\nLibrary",
          (ex.GE + .031, -.66, 1.82), (0, 1, 0), .060, white, coll)
    label("HIKS_R04_West_Door_Identification", "Hicks\nUndergraduate\nLibrary",
          (ex.GW - .031, -1.84, 1.82), (0, -1, 0), .060, white, coll)


def floor_tiles(surface, bed, region, palettes, mortar):
    """Set paired, alternating tile blocks out from the asset's local axes."""
    x0, x1, y0, y1 = region
    box(bed, x0, x1, y0, y1, -.23, FFL - .002, mortar)
    module, grout = .20, .0016
    for ix in range(math.floor(x0 / module), math.ceil(x1 / module)):
        for iy in range(math.floor(y0 / module), math.ceil(y1 / module)):
            x, y = ix * module, iy * module
            for half in range(2):
                if (ix + iy) % 2:
                    a, b, c, d = x, x + module, y + half * .10, y + (half + 1) * .10
                else:
                    a, b, c, d = x + half * .10, x + (half + 1) * .10, y, y + module
                a, b = max(a + grout, x0), min(b - grout, x1)
                c, d = max(c + grout, y0), min(d - grout, y1)
                if a < b and c < d:
                    index = ((ix * 73856093) ^ (iy * 19349663) ^ (half * 83492791)) % len(palettes)
                    geo.hquad(surface, (a, b, c, d), FFL, palettes[index])


def ribbon(builder, start, end, width, d0, d1, material):
    start, end = Vector(start), Vector(end)
    off = Vector((start.y - end.y, end.x - start.x, 0)).normalized() * width / 2
    z0, z1 = Vector((0, 0, d0)), Vector((0, 0, d1))
    corners = [start - off, end - off, end + off, start + off]
    geo.hexa(builder, [tuple(p + z0) for p in corners], [tuple(p + z1) for p in corners], material)


def guard(builder, start, end, oak, bronze, slab=True):
    if slab:
        ribbon(builder, start, end, .15, 0, .077, bronze)
    ribbon(builder, start, end, .105, .86, 1.065, oak)
    ribbon(builder, start, end, .118, 1.06, 1.078, oak)
    a, b = Vector(start), Vector(end)
    count = round((b.xy - a.xy).length / .13)
    for i in range(count + 1):
        x, y, z = a.lerp(b, i / count)
        thick = .038 if i in (0, count) else .016
        box(builder, x - thick/2, x + thick/2, y - thick/2, y + thick/2, z + .03, z + .875, bronze)


def stair(builder, rail, start_x, end_x, y0, y1, low, high, m):
    """Build the fourteen independent open treads between the landing faces."""
    count = 15
    riser = (high - low) / count
    run = (end_x - start_x) / (count - 1)
    for step in range(count - 1):
        x0 = start_x + step * run
        x1 = x0 + run
        z = low + (step + 1) * riser
        box(builder, x0, x1, y0, y1, z - .082, z, m["tread"])
        nose = x0 + math.copysign(.023, run)
        box(builder, x0, nose, y0, y1, z - .008, z + .002, m["nosings"])
    for y in (y0 + .055, y1 - .055):
        a = (start_x, y, low + riser)
        b = (end_x, y, high - riser)
        ribbon(builder, a, b, .10, -.27, -.06, m["bronze"])
        guard(rail, a, b, m["oak"], m["bronze"], slab=False)


def cylinder(builder, x, y, r, z0, z1, material, capped=True):
    low = [(x + r * math.cos(i * math.tau / 24), y + r * math.sin(i * math.tau / 24), z0) for i in range(24)]
    high = [(x_, y_, z1) for x_, y_, _ in low]
    for i in range(24):
        j = (i + 1) % 24
        builder.face([low[i], low[j], high[j], high[i]], material)
    if capped:
        builder.face(high, material, (0, 0, 1))


def foyer(m, log):
    collection = bpy.data.collections.new("HIKS_R04_Pavilion_Interior")
    ASSET.children.link(collection)
    surfaces, bed, makeup = mesh("Quarry_Tile"), mesh("Pavilion_Slab"), mesh("Vestibule_Runners")
    walls, windows = mesh("Foyer_Stair_Walls"), mesh("Vestibule_Inner_Glazing")
    doors = mesh("Vestibule_Bronze_Doors")
    acoustic, troffers = mesh("Acoustic_Grid"), mesh("Linear_Troffers")
    flights, rails, furniture = mesh("Four_Switchback_Flights"), mesh("Oak_Bronze_Guards"), mesh("Foyer_Urns")
    bronze, plaster = m["bronze"], m["plaster"]

    # The former continuous slab is rebuilt around two open stair voids.
    bounds = (ex.GW - .12, ex.GE + .12, ex.GS - .12, ex.GN + .075)
    wells = [(WEST, WEST_BRIDGE, STAIR_SOUTH, STAIR_NORTH),
             (EAST_BRIDGE, EAST, STAIR_SOUTH, STAIR_NORTH)]
    mats_rects = [(ex.GW, ex.GE, -2.25, -1.34), (ex.GW, ex.GE, -1.305, -.401),
                  (-.91, .91, ex.GS, -2.25)]
    for r in geo.grid_region(bounds, wells):
        floor_tiles(surfaces, bed, r, m["tiles"], m["grout"])
    for x0, x1, y0, y1 in mats_rects:
        box(makeup, x0, x1, y0, y1, .029, .036, m["runner"])
        for y in (y0, y1):
            box(makeup, x0, x1, y - .007, y + .007, .031, .038, m["trim"])

    for x, a, b in ((WEST, -2.405, -.185), (EAST, -2.42, -.185)):
        wall_x = x - math.copysign(.08, x)
        box(walls, x, x + math.copysign(.17, x), -.185, ex.GN - .10, MID - .30, 2.93, plaster)
        box(walls, x, x + math.copysign(.17, x), a, b, 2.49, 2.93, plaster)
        box(walls, x, x + math.copysign(.17, x), ex.GS, a, FFL, 2.93, plaster)
        fr = lambda u, n, z: (x + n, u, z)
        ex.door(doors, windows, fr, a, b, bronze, m["inner_glass"], (1, 0, 0))
        mid = (a + b) / 2
        box(doors, wall_x - .025, wall_x + .025, mid - .17, mid + .17, 2.55, 2.68, m["exit_case"])
        label(f"HIKS_R04_{'West' if x < 0 else 'East'}_EXIT", "EXIT",
              (wall_x - math.copysign(.028, x), mid, 2.615), (0, 1 if x < 0 else -1, 0),
              .103, m["exit_letter"], collection)

    # Mechanical pockets and the paired elevator portals define the south vestibule.
    for a, b in ((-12.82, -3.72), (3.376, 12.86)):
        box(walls, a, b, ex.GS, ex.GS + .16, FFL, 2.94, m["dark"])
        box(walls, a, b, ELEVATOR_NORTH - .16, ELEVATOR_NORTH, FFL, 2.94, plaster)
    for x, a, b in ((-3.72, -6.40, -3.72), (3.376, 3.376, 6.48)):
        sign = -1 if x < 0 else 1
        box(walls, a, b, ex.GS + .16, ex.GS + .32, GROUND, 2.93, plaster)
        for level in (FFL, GROUND):
            box(walls, x, x + sign * .16, ex.GS + .32, -5.1, level, level + 2.92, plaster)
            box(walls, x, x + sign * .16, -3.58, ELEVATOR_NORTH, level, level + 2.92, plaster)
            box(walls, x, x + sign * .16, -5.1, -3.58, level + 2.16, level + 2.92, plaster)
            box(doors, x + sign * .018, x + sign * .067, -5.11, -3.57, level, level + 2.17, m["trim"])
            for y0, y1 in ((-5.06, -4.351), (-4.343, -3.62)):
                box(doors, x - sign * .006, x + sign * .015, y0, y1, level + .02, level + 2.10, m["elevator"])
            box(doors, x - sign * .025, x + sign * .004, -3.44, -3.35, level + .94, level + 1.13, bronze)
    fr = lambda u, n, z: (u, ELEVATOR_NORTH - .04 + n, z)
    ex.door(doors, windows, fr, -1.06, 1.06, bronze, m["inner_glass"], (0, -1, 0))
    for a, b in ((-3.72, -1.06), (1.06, 3.376)):
        box(walls, a, b, ELEVATOR_NORTH - .089, ELEVATOR_NORTH, 2.48, 2.94, plaster)
        ex.storefront2(doors, windows, fr, [("bays", a, b, 2, .09)], bronze, m["inner_glass"], (0, -1, 0), m)

    # Opaque side pockets still back the East and West storefront glazing.
    for x0, x1, y0, y1 in ((WEST - .20, ex.GW + .01, .02, 4.75), (EAST + .20, ex.GE - .01, .02, 4.84)):
        box(walls, x0, x1, y0, y0 + .10, FFL, 2.94, m["dark"])
        box(acoustic, x0, x1, y0, y1, 2.58, 2.64, m["dark"])

    # North wall and pier lining are exposed running-bond brick. Match the glass setbacks.
    box(walls, WEST, EAST, ex.GN - .055, ex.GN, GROUND, -.005, m["brick"])
    box(walls, WEST, EAST, ex.GN - .055, ex.GN, 2.495, 2.94, m["brick"])
    box(walls, WEST, EAST, ex.GN - .055, ex.GN, -.005, .66, m["brick"])
    for a, b in ((-4.48, -3.06), (2.99, 4.41)):
        box(walls, a, b, ex.GN - .055, ex.GN + .072, .66, 2.495, m["brick"])
    box(walls, WEST, EAST, STAIR_SOUTH - .104, STAIR_SOUTH, MID - .24, -.23, plaster)
    for a, b in ((WEST, -3.21), (3.21, EAST)):
        box(walls, a, b, -1.72, -1.55, GROUND, MID - .24, plaster)
    fr = lambda u, n, z: (u, -1.635 + n, z + GROUND)
    for a, b in ((-3.21, -.07), (.07, 3.21)):
        ex.door(doors, windows, fr, a, b, bronze, m["inner_glass"], (0, -1, 0))

    for outer, inner, bend in ((WEST, WEST_BRIDGE, -6.79), (EAST, EAST_BRIDGE, 6.72)):
        sign = 1 if outer > 0 else -1
        guard(rails, (inner, STAIR_SOUTH - .016, FFL), (outer, STAIR_SOUTH - .016, FFL), m["oak"], bronze)
        guard(rails, (inner - sign*.025, STAIR_SOUTH, FFL), (inner - sign*.025, 3.62, FFL), m["oak"], bronze)
        stair(flights, rails, inner, bend, 1.74, 3.44, GROUND, MID, m)
        stair(flights, rails, bend, inner, 3.62, 5.47, MID, FFL, m)
        box(flights, outer, bend, 1.74, 5.47, MID - .22, MID, m["tiles"][1])
        for y0, y1 in ((1.75, 3.44), (3.62, 5.46)):
            ribbon(flights, (outer, y0, MID), (outer, y1, MID), .14, -.33, -.146, bronze)
        guard(rails, (outer - sign*.06, 1.74, MID), (bend, 1.74, MID), m["oak"], bronze)
        guard(rails, (bend - sign*.015, 3.44, MID), (bend - sign*.015, 3.62, MID), m["oak"], bronze)
        # Slightly inset corner urn with a contrasting rolled lip and dark opening.
        for x, y in ((inner - sign*.29, .10), (outer - sign*.26, .08)):
            cylinder(furniture, x, y, .145, FFL, .626, bronze)
            cylinder(furniture, x, y, .149, .621, .653, m["trim"], capped=False)
            cylinder(furniture, x, y, .128, .598, .623, m["dark"])

    # Off-white acoustic tiles and shallow taupe beams over occupied zones.
    occupied = [(WEST, EAST, ELEVATOR_NORTH, ex.GN - .045),
                (ex.GW, WEST, -2.42, -.185), (EAST, ex.GE, -2.42, -.185),
                (-3.72, 3.376, ex.GS, ELEVATOR_NORTH)]
    for x0, x1, y0, y1 in occupied:
        box(acoustic, x0, x1, y0, y1, 2.978, 3.05, m["acoustic"])
        for i in range(math.ceil(x0 / .60), math.floor(x1 / .60) + 1):
            x = i * .60
            box(acoustic, x - .008, x + .008, y0, y1, 2.968, 2.979, m["grid"])
            if i % 4 == 0:
                box(acoustic, x - .09, x + .09, y0, y1, 2.86, 2.976, m["beam"])
        for i in range(math.ceil(y0 / 1.20), math.floor(y1 / 1.20) + 1):
            y = i * 1.20
            box(acoustic, x0, x1, y - .009, y + .009, 2.968, 2.979, m["grid"])
        for i in range(math.ceil((x0 - .36) / 2.4), math.floor((x1 - .84) / 2.4) + 1):
            x = i * 2.4 + .60
            for j in range(math.ceil((y0 + .35) / 1.55), math.floor((y1 - .35) / 1.55) + 1):
                y = j * 1.55
                box(troffers, x - .605, x + .605, y - .145, y + .145, 2.952, 2.978, m["grid"])
                box(troffers, x - .59, x + .59, y - .122, y + .122, 2.945, 2.953, m["troffer"])
    # Small floor infill closes the unsupported aperture above the basement.
    box(bed, -2.50, 2.50, -1.95, 5.58, -5.60, GROUND + .003, m["grout"])
    for item in (surfaces, bed, makeup, walls, windows, doors, acoustic, troffers, flights, rails, furniture):
        item.build(collection, ROOT, log["created"])
    log.update({"pavilion_FFL_m": FFL, "ground_FFL_m": GROUND,
                "intermediate_landing_m": MID, "risers_per_flight": 15,
                "riser_height_m": (FFL - GROUND) / 30,
                "stair_clear_lane_m": [1.70, 1.85], "archival_murals_in_today_asset": False})


def material_palette():
    m = mats.build_all(ex.P)
    for key, name, color, rough in (
        ("bronze", "Foyer_Bronze", (.046, .030, .022), .40),
        ("grout", "Quarry_Grout", (.22, .164, .116), .85),
        ("acoustic", "Acoustic_Tiles", (.67, .65, .60), .93),
        ("grid", "Acoustic_Tee_Grid", (.41, .40, .37), .63),
        ("beam", "Taupe_Beams", (.16, .123, .091), .67),
        ("elevator", "Elevator_Bronze_Panels", (.25, .217, .16), .36),
        ("trim", "Brushed_Aluminium", (.48, .46, .41), .36),
        ("tread", "Brown_Composition_Treads", (.115, .080, .056), .65),
        ("nosings", "Stair_Nosings", (.265, .232, .195), .46),
        ("exit_case", "Exit_Box", (.29, .12, .072), .62)):
        m[key] = mats.plain("HIKS_R04_" + name, color, rough,
                            .64 if key in {"trim", "elevator", "bronze"} else 0)
    m["tiles"] = [mats.noisy(f"HIKS_R04_Quarry_Tile_{i + 1}",
                             tuple(value * factor for value in (.30, .155, .088)),
                             tuple(value * factor for value in (.23, .124, .080)),
                             13.0, rough=.62, bumpstr=.12, fine=160)
                  for i, factor in enumerate((.72, .88, .94, 1.03, 1.14))]
    m["oak"] = mats.noisy("HIKS_R04_Oak", (.30, .155, .065), (.19, .079, .027),
                          5.5, rough=.48, bumpstr=.06, fine=72)
    m["runner"] = mats.noisy("HIKS_R04_Cocoa_Runners", (.067, .048, .024), (.034, .025, .014),
                             55, rough=.90, bumpstr=.20, fine=150)
    m["troffer"] = mats.plain("HIKS_R04_Troffer_Lens", (.78, .76, .70), .55,
                              emit=(1, .94, .81), estr=5.5)
    m["exit_letter"] = mats.plain("HIKS_R04_Illuminated_Exit", (.98, .72, .44), .53,
                                  emit=(1, .39, .15), estr=1.6)
    # This is a single outward-facing sheet. Use the front Fresnel response only on
    # the exterior side so an interior eye can see through the window instead of
    # receiving the false total internal reflection of an infinitely thick pane.
    exterior_glass = m["glass"].node_tree
    render_out = next(node for node in exterior_glass.nodes if node.type == "OUTPUT_MATERIAL")
    original = render_out.inputs["Surface"].links[0].from_socket
    geometry = exterior_glass.nodes.new("ShaderNodeNewGeometry")
    clear = exterior_glass.nodes.new("ShaderNodeBsdfTransparent")
    clear.inputs["Color"].default_value = (.65, .61, .56, 1.0)
    mix = exterior_glass.nodes.new("ShaderNodeMixShader")
    exterior_glass.links.new(geometry.outputs["Backfacing"], mix.inputs[0])
    exterior_glass.links.new(original, mix.inputs[1])
    exterior_glass.links.new(clear.outputs[0], mix.inputs[2])
    exterior_glass.links.new(mix.outputs[0], render_out.inputs["Surface"])
    m["inner_glass"] = mats.glass("HIKS_R04_Interior_Clear_Glass", ior=1.45,
                                 tcol=(.85, .84, .78), gcol=(.81, .80, .77), rough=.018)
    return m


def main():
    destination, report = map(Path, sys.argv[sys.argv.index("--") + 1:])
    baseline = Path(bpy.data.filepath)
    if hashlib.sha256(baseline.read_bytes()).hexdigest() != BASE_SHA:
        raise RuntimeError("Reopen the exact independently reviewed r03 source.")
    log = {"revision": "r04", "baseline_sha256": BASE_SHA, "removed": [], "created": [], "berms": []}
    replace_names = {
        "HIKS_SP_Brick_Walls", "HIKS_SP_Storefront_Frames", "HIKS_SP_Storefront_Glass",
        "HIKS_SP_Recess_Fascia_Soffit", "HIKS_SP_Berm_Pavers", "HIKS_SP_Berm_Hip_Bands",
        "HIKS_SP_Berm_Toe_Curbs", "HIKS_SP_Berm_Cheek_Walls", "HIKS_SP_Berm_Hip_Stones",
        "HIKS_SP_Brick_Details", "HIKS_SP_Lobby_Floor", "HIKS_SP_Lobby_Ceiling",
        "HIKS_SP_Lobby_Backing_Core", "HIKS_SP_Lobby_Bulkheads",
        "HIKS_Atrium_Bronze_Guardrails", "HIKS_Central_Spiral_Staircase",
    }
    for name in sorted(replace_names):
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
        log["removed"].append(name)
    bpy.data.collections.remove(bpy.data.collections["05_Atrium_and_SpiralStairs"])
    # Two schematic seating islands from the original model encroached on the documented
    # Ground stair entrances. Remove their table and support assemblies as complete groups.
    for item in list(ASSET.all_objects):
        if item.name.startswith("HIKS_R2_Bistro_Table_") and item.location.y > 2.0:
            log["removed"].append(item.name)
            bpy.data.objects.remove(item, do_unlink=True)
    # Remove the orphaned data blocks before creating their replacements.
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    material = material_palette()
    # Keep the reviewed exterior bronze and use the slightly warmer bronze indoors.
    interior_bronze = material["bronze"]
    material["bronze"] = bpy.data.materials.get("HIKS_SP_Dark_Bronze_Metal") or interior_bronze
    exterior(material, log)
    material["bronze"] = interior_bronze
    foyer(material, log)
    notes = bpy.data.texts["EVIDENCE_AND_INTERIOR_NOTES.txt"]
    notes.from_string(
        "HICKS r04. Read audit/hicks_library/second_pass/r04/builder_notes.md.\n"
        "The reconstructed Level 1 pavilion and paired Ground stairs supersede the r03 lobby/spiral.\n"
        "The underlying shallow G/B representation remains incomplete.\n\n" + notes.as_string()
    )
    bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), compress=True)
    log["asset_sha256"] = hashlib.sha256(destination.read_bytes()).hexdigest()
    report.write_text(json.dumps(log, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
