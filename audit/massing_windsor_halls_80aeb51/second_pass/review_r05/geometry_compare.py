import collections
import json
from pathlib import Path
import sys

baseline, candidate = map(Path, sys.argv[1:])
a = json.loads(baseline.read_text())
b = json.loads(candidate.read_text())
print(
    "version",
    b["version"],
    "objects",
    len(a["objects"]),
    len(b["objects"]),
    "images",
    len(b["images"]),
    "packed",
    sum(i[1] for i in b["images"]),
    "libraries",
    b["libraries"],
)
for name in sorted(set(a["objects"]) | set(b["objects"])):
    x = a["objects"].get(name)
    y = b["objects"].get(name)
    if not x or not y:
        print("ADDED/REMOVED", name)
        continue
    if x["type"] != "MESH":
        if x["matrix"] != y["matrix"]:
            print("TRANSFORM", name)
        continue

    def counts(d):
        return collections.Counter(
            json.dumps(f, separators=(",", ":")) for f in d["faces"]
        )

    c = counts(x)
    d = counts(y)
    removed = c - d
    added = d - c
    if (
        removed
        or added
        or x["matrix"] != y["matrix"]
        or x["materials"] != y["materials"]
        or x["modifiers"] != y["modifiers"]
    ):
        print(
            "\nCHANGED",
            name,
            "faces",
            len(x["faces"]),
            len(y["faces"]),
            "removed",
            sum(removed.values()),
            "added",
            sum(added.values()),
            "matrix",
            x["matrix"] == y["matrix"],
        )
        mats = collections.Counter()
        mn = [1e9] * 3
        mx = [-1e9] * 3
        for s, n in removed.items():
            mat, pts = json.loads(s)
            mats[mat] += n
            for pt in pts:
                for i in range(3):
                    mn[i] = min(mn[i], pt[i])
                    mx[i] = max(mx[i], pt[i])
        print("removed materials", mats.most_common(), "bounds", mn, mx)
