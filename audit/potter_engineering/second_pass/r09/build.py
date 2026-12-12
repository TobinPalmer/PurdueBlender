"""Separate the modeled Potter Room 254 crossing pipe from the mains."""

import bpy
import hashlib
from pathlib import Path
import sys

output = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
baseline = Path(bpy.data.filepath).resolve()
if output == baseline:
    raise ValueError("Choose a separate output path for r09.")
with baseline.open("rb") as file:
    if (
        hashlib.file_digest(file, "sha256").hexdigest()
        != "2f19190a875c66f17428fd86e51e61000cb45ace7d2c7a637852e0e54aa2b70a"
    ):
        raise ValueError("Open the frozen r08 asset in Blender first.")

# Separation in the model. The 2016 photo does not establish a surveyed route.
crossing = bpy.data.objects["POTR_r08_254_cross_pipe"]
crossing.location.z -= 0.20
crossing.location.x += 1.30
bpy.ops.wm.save_as_mainfile(filepath=str(output))
