"""Print numbered source lines matching any term (case-insensitive): python grep_src.py <file> <term1> [term2 ...]
Context economy helper (brief 2.6): avoids reading whole builder files to find a code region."""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding="utf-8").splitlines()
terms = [t.lower() for t in sys.argv[2:]]
for i, line in enumerate(src, 1):
    low = line.lower()
    if any(t in low for t in terms):
        print("%5d: %s" % (i, line.rstrip()[:150]))
