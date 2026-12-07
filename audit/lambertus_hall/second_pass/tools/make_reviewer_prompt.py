"""Fill the reviewer prompt template with the revision data and the brief's Reviewer rules 1-13 (verbatim).

python audit/lambertus_hall/second_pass/tools/make_reviewer_prompt.py <rev> <sha256> <primary|confirmation> <review_dir>
Writes audit/lambertus_hall/second_pass/tools/prompts/<review_dir>_prompt.md and prints its path.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
TPL = os.path.join(ROOT, "audit", "lambertus_hall", "second_pass", "tools", "reviewer_prompt_template.md")
BRIEF = os.path.join(ROOT, "audit", "second_pass_rossen_next30", "AGENT_BRIEF.md")

rev, sha, rtype, rdir = sys.argv[1:5]
assert re.fullmatch(r"[0-9a-f]{64}", sha), "sha256 must be 64 lowercase hex digits"
assert rtype in ("primary", "confirmation")
body = open(TPL, encoding="utf-8").read().split("\n---\n", 1)[1].strip("\n")
lines = open(BRIEF, encoding="utf-8").read().splitlines()
start = next(i for i, ln in enumerate(lines) if ln.startswith("1. **Identity.**"))
end = next(i for i, ln in enumerate(lines) if ln.startswith("## 11. Finish"))
rules = "\n".join(lines[start:end]).rstrip()
assert "13. **Finish.**" in rules and "\n### " not in rules, "rule block boundaries changed"
body = (body.replace("{REV}", rev).replace("{SHA}", sha).replace("{primary|confirmation}", rtype)
        .replace("{REVIEW_DIR}", rdir))
body = re.sub(r"\{PASTE RULES[^}]*\}", lambda m: rules, body)
assert "{" not in re.sub(r"`[^`]*`", "", body.split("### Reviewer rules")[0]), "unfilled placeholder"
out_dir = os.path.join(ROOT, "audit", "lambertus_hall", "second_pass", "tools", "prompts")
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, rdir + "_prompt.md")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(body + "\n")
print(out, "lines", body.count("\n") + 1, "brief lines", start + 1, "-", end)
