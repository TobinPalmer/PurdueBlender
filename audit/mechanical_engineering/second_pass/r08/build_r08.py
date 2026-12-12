"""Apply the photograph-informed r08 finish changes to the frozen r07 asset."""

import argparse
import hashlib
from pathlib import Path
import sys

import bpy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.baseline.resolve() == args.output.resolve():
        parser.error("Choose a separate output path for the new revision.")
    with args.baseline.open("rb") as file:
        if hashlib.file_digest(file, "sha256").hexdigest() != "8199925d3460870e50ce2b1517477050aebc071cb3d72d5159797ff98e62681a":
            parser.error("The baseline must be the frozen r07 library.")
    bpy.ops.wm.open_mainfile(filepath=str(args.baseline.resolve()))
    # From r07 frozen baseline; preserve transforms, topology, and collection membership.
    brick=bpy.data.materials['ME_SP_Brick_Gatewood_Red']
    t=next(n for n in brick.node_tree.nodes if n.type=='TEX_BRICK')
    # M24: moderate the red cast; do not claim a calibrated color match.
    t.inputs['Color1'].default_value=(0.153,0.058,0.041,1)
    t.inputs['Color2'].default_value=(0.090,0.035,0.026,1)
    brick.diffuse_color=(0.153,0.058,0.041,1)
    # I14: the observed light-well surfaces are pale, not buff. This material is
    # assigned only to the Gatewood light-well mesh in the baseline.
    well=bpy.data.materials['ME_SP_Precast_Buff_Light_Well']
    well.diffuse_color=(0.84,0.83,0.79,1)
    well.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(0.84,0.83,0.79,1)
    # I14: localize brighter tile and less prominent grid to the atrium ceiling.
    for name in ['ME_SP_Interior_Gatewood_Atrium_ceil_bar','ME_SP_Interior_Gatewood_Atrium_ceil_g3']:
        obj=bpy.data.objects[name]
        mat=obj.data.materials[0].copy();mat.name='ME_R08_Atrium_White_Ceiling_'+name.rsplit('_',1)[-1]
        obj.data.materials[0]=mat
        tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_BRICK')
        tex.inputs['Color1'].default_value=(0.90,0.90,0.88,1)
        tex.inputs['Color2'].default_value=(0.87,0.87,0.85,1)
        tex.inputs['Mortar'].default_value=(0.70,0.70,0.68,1)
        mat.diffuse_color=(0.90,0.90,0.88,1)
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output.resolve()), compress=True)


if __name__ == "__main__":
    main()
