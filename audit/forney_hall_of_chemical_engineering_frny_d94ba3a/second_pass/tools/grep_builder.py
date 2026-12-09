"""Syntax-check the Forney builder and print line numbers of given regex patterns.

usage: python grep_builder.py [--file PATH] PATTERN [PATTERN ...]
"""
import ast
import re
import sys
from pathlib import Path

ID = 'massing_forney_hall_of_chemical_engineering_frny_d94ba3a'
WC = Path(__file__).resolve().parents[4]
args = sys.argv[1:]
path = WC / 'modular' / 'buildings' / 'second_pass' / ('build_%s_second_pass.py' % ID)
if args[:1] == ['--file']:
    path = Path(args[1]); args = args[2:]
src = path.read_text(encoding='utf-8')
lines = src.splitlines()
try:
    ast.parse(src)
    print('SYNTAX OK', path.name, len(lines), 'lines')
except SyntaxError as e:
    print('SYNTAX ERROR line', e.lineno, e.msg)
    lo = max(0, (e.lineno or 1) - 4)
    for i in range(lo, min(len(lines), lo + 7)):
        print('%5d: %s' % (i + 1, lines[i][:160]))
for pat in args:
    rx = re.compile(pat)
    hits = [i for i, ln in enumerate(lines) if rx.search(ln)]
    print('--- %s (%d hits)' % (pat, len(hits)))
    for i in hits[:40]:
        print('%5d: %s' % (i + 1, lines[i].strip()[:150]))
