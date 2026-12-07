"""Extract read-only copies of files from origin/master into the Peirce cache folder.

python git_extract.py <dest_dir> <path> [<path> ...]
Uses only `git show origin/master:<path>` (read-only).
"""
import subprocess
import sys
from pathlib import Path

dest = Path(sys.argv[1])
dest.mkdir(parents=True, exist_ok=True)
for p in sys.argv[2:]:
    r = subprocess.run(["git", "show", f"origin/master:{p}"], capture_output=True)
    if r.returncode != 0:
        print("FAIL", p, r.stderr.decode(errors="replace")[:200])
        continue
    out = dest / p.replace("/", "__")
    out.write_bytes(r.stdout)
    print("OK", out.name, len(r.stdout))
