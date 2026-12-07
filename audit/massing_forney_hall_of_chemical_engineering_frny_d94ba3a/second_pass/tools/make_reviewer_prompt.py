"""Forney Hall (FRNY): assemble a reviewer prompt = head template (placeholders) + brief section 10 "Reviewer rules"
copied verbatim from the CURRENT brief (text between '### Reviewer rules' and '## 11. Finish').

  python audit/<id>/second_pass/tools/make_reviewer_prompt.py --head <head.md> --rev r02 --type primary \
      --sha <sha256> --folder review_r02 --out <prompt.md>
"""
import argparse
import os
import re

WC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
BRIEF = os.path.join(WC, 'audit', 'second_pass_rossen_next30', 'AGENT_BRIEF.md')

ap = argparse.ArgumentParser()
ap.add_argument('--head', required=True)
ap.add_argument('--rev', required=True)
ap.add_argument('--type', required=True, choices=['primary', 'confirmation'])
ap.add_argument('--sha', required=True)
ap.add_argument('--folder', required=True)
ap.add_argument('--out', required=True)
a = ap.parse_args()
if not re.fullmatch(r'[0-9a-f]{64}', a.sha):
    raise SystemExit('bad sha')
brief = open(BRIEF, encoding='utf-8').read()
i = brief.index('### Reviewer rules')
j = brief.index('## 11. Finish')
rules = brief[i:j].strip().split('\n', 1)[1].strip()
head = open(a.head, encoding='utf-8').read()
for k, v in (('{REV}', a.rev), ('{TYPE}', a.type), ('{SHA}', a.sha), ('{FOLDER}', a.folder)):
    head = head.replace(k, v)
if '{' in re.sub(r'`[^`]*`', '', head).replace('{facade', '').replace('{score', '').replace('{"', ''):
    left = sorted(set(re.findall(r'\{[A-Z]+\}', head)))
    if left:
        raise SystemExit('unfilled placeholders: %s' % left)
txt = head.rstrip() + '\n\n## Reviewer rules (verbatim from the brief, section 10)\n\n' + rules + '\n'
with open(a.out, 'w', encoding='utf-8') as f:
    f.write(txt)
print('wrote', a.out, len(txt), 'chars;', 'rules lines', rules.count('\n') + 1,
      '; rule1 skill line present:', 'think-like-claude' in rules, '; below-grade bullet present:', 'Below-grade levels' in rules)
