"""Print builder lines matching any of the given regex patterns (with line numbers). Plain Python.
python grep_builder.py <file> <pattern> [<pattern> ...]"""
import re, sys

path = sys.argv[1]
pats = [re.compile(p) for p in sys.argv[2:]]
for i, line in enumerate(open(path, encoding="utf-8"), 1):
    if any(p.search(line) for p in pats):
        print("%5d: %s" % (i, line.rstrip()[:150]))
