# lawson_hall: freeze the builder sources of one revision as *_<rev>.py copies (imports re-pointed).
# python audit/lawson_hall/second_pass/tools/snapshot.py <rev>
import sys, os, re
WC = r"C:\Users\gotse\.t3\scratch\2026-12-07-look-at-my-github-purdue-ceb6a59b\PurdueBlender-next30"
rev = sys.argv[1]
MB = os.path.join(WC, "modular", "buildings"); SPD = os.path.join(MB, "second_pass")
NAMES = ["build_lawson_hall_lib", "build_lawson_hall_p1_walls", "build_lawson_hall_p2_se", "build_lawson_hall_p3_misc"]

def fix(t):
    for n in NAMES:
        t = re.sub(r"\b%s\b" % n, n + "_" + rev, t)
    return t

for n in NAMES:
    t = open(os.path.join(SPD, n + ".py"), encoding="utf-8").read()
    open(os.path.join(SPD, "%s_%s.py" % (n, rev)), "w", encoding="utf-8", newline="").write(fix(t))
t = open(os.path.join(MB, "build_lawson_hall_second_pass.py"), encoding="utf-8").read()
t = fix(t).replace('os.environ.get("LWSN_REV", "r01")', 'os.environ.get("LWSN_REV", "%s")' % rev)
hdr = "# Frozen copy of build_lawson_hall_second_pass.py for revision %s (imports point at the *_%s part files).\n" % (rev, rev)
open(os.path.join(MB, "build_lawson_hall_second_pass_%s.py" % rev), "w", encoding="utf-8", newline="").write(hdr + t)
print("snapshot", rev, "ok")
