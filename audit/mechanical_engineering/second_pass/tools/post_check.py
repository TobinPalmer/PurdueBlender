"""Post-build check in ONE Blender process: the batch fresh_open_check.py (unchanged, exec'd with its own argv)
followed by diag_bounds.py.

blender -b <asset> --python post_check.py -- <fresh_open_out.json> <diag_out.json>
"""
import os
import sys

a = sys.argv[sys.argv.index("--") + 1:]
fo_out, diag_out = a[0], a[1]
HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
FOC = os.path.join(WC, "audit", "second_pass_rossen_next30", "tools", "fresh_open_check.py")
base = sys.argv[:sys.argv.index("--") + 1]
sys.argv = base + ["Asset_mechanical_engineering", "Building_mechanical_engineering",
                   "AssetRoot_mechanical_engineering", fo_out]
exec(compile(open(FOC, encoding="utf-8").read(), FOC, "exec"), {"__name__": "__main__", "__file__": FOC})
sys.argv = base + [diag_out]
DG = os.path.join(HERE, "diag_bounds.py")
exec(compile(open(DG, encoding="utf-8").read(), DG, "exec"), {"__name__": "__main__", "__file__": DG})
