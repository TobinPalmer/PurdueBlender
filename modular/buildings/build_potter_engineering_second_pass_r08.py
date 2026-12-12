"""Add source-informed services to the frozen Potter Engineering r07 library."""

import argparse
import hashlib
from pathlib import Path
import sys

import bpy
from mathutils import Vector

BASELINE_SHA256 = "936a81ef714e4bf24e5eb2f85dcae6e2e4b4da61cb9e7d3617bd7494bfd7c2ac"


def material(name, color):
    finish = bpy.data.materials.new(name)
    finish.diffuse_color = (*color, 1)
    finish.roughness = 0.65
    return finish


def pipe(collection, name, start, end, radius, finish):
    start, end = Vector(start), Vector(end)
    direction = end - start
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12, radius=radius, depth=direction.length, location=(start + end) / 2,
    )
    assembly = bpy.context.object
    assembly.name = name
    assembly.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    for source in list(assembly.users_collection):
        source.objects.unlink(assembly)
    collection.objects.link(assembly)
    assembly.data.materials.append(finish)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.baseline.resolve() == args.output.resolve():
        parser.error("Choose a separate output path for the new revision.")
    with args.baseline.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != BASELINE_SHA256:
            parser.error("The baseline must be the frozen r07 library.")

    bpy.ops.wm.open_mainfile(filepath=str(args.baseline.resolve()))
    collection = bpy.data.collections["Asset_potter_engineering"]
    dark = material("POTR_r08_Lab_Service_Dark_Metal", (0.105, 0.115, 0.12))
    pale = material("POTR_r08_Lab_Service_Pale_Pipe", (0.58, 0.57, 0.51))

    # The 2016 Potter study, p. 232, shows the service types. Their routing is estimated.
    runs = [
        ("dark_main", (32.15, 27.22, 7.13), (37.55, 27.22, 7.13), 0.075, dark),
        ("pale_main", (32.15, 27.58, 7.08), (37.55, 27.58, 7.08), 0.055, pale),
        ("conduit", (32.15, 27.83, 7.17), (37.55, 27.83, 7.17), 0.026, dark),
        ("cross_pipe", (34.25, 27.0, 7.02), (34.25, 32.55, 7.02), 0.045, pale),
    ]
    for label, start, end, radius, finish in runs:
        pipe(collection, f"POTR_r08_254_{label}", start, end, radius, finish)
    for x in (32.4, 34.4, 36.4):
        for y in (27.22, 27.58):
            pipe(collection, "POTR_r08_254_service_hanger", (x, y, 7.15), (x, y, 7.32), 0.012, dark)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()))


if __name__ == "__main__":
    main()
