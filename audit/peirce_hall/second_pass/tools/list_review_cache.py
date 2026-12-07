"""Read-only helper: list the r01 reviewer cache and find how the aerial tile was georeferenced."""
import glob
import os
import re

WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
RC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\cache\peirce_hall\review_r01"
print("== review cache")
for p in sorted(glob.glob(os.path.join(RC, "*"))):
    print("%10d  %s" % (os.path.getsize(p) if os.path.isfile(p) else -1, os.path.basename(p)))
print("== aerial-like files in research")
for p in glob.glob(os.path.join(WC, "research", "second_pass", "buildings", "*", "**", "*"), recursive=True):
    b = os.path.basename(p).lower()
    if any(k in b for k in ("aerial", "esri", "ortho", "4326", "imagery")):
        print("%10d  %s" % (os.path.getsize(p) if os.path.isfile(p) else -1, os.path.relpath(p, WC)))
print("== georef lines in reviewer scripts")
for p in sorted(glob.glob(os.path.join(RC, "*.py"))):
    with open(p, encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
    for i, ln in enumerate(lines):
        if re.search(r"4326|aerial|bbox|BOUNDS|lon|lat0|registr|shift", ln, re.I):
            print("%s:%d: %s" % (os.path.basename(p), i + 1, ln.rstrip()[:200]))
