# lawson_hall: fill the reviewer prompt template with revision, SHA, type and the verbatim brief section 10 rules.
# python audit/lawson_hall/second_pass/tools/fill_prompt.py <rev> <sha256> <primary|confirmation> <folder>
import sys, os
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
rev, sha, typ, folder = sys.argv[1:5]
tl = os.path.join(WC, "audit", "lawson_hall", "second_pass", "tools")
t = open(os.path.join(tl, "review_prompt_template.md"), encoding="utf-8").read()
b = open(os.path.join(WC, "audit", "second_pass_rossen_next30", "AGENT_BRIEF.md"), encoding="utf-8").read().splitlines()
i0 = next(i for i, l in enumerate(b) if l.startswith("### Reviewer rules")) + 1
i1 = next(i for i, l in enumerate(b) if l.startswith("## 11. Finish"))
rules = "\n".join(b[i0:i1]).strip()
t = t.replace("{REV}", rev).replace("{SHA}", sha).replace("{TYPE}", typ).replace("{FOLDER}", folder).replace("{RULES}", rules)
out = os.path.join(tl, "review_prompt_%s.md" % folder)
open(out, "w", encoding="utf-8").write(t)
print("prompt", out, len(t))
