"""Summarise a knoy builder build_log.json: small keys in full, big keys truncated.

usage: python summ_build_log.py <build_log.json> <out.txt> [--full key1,key2]
"""
import json
import sys

SKIP = {"log", "final_objects", "untouched", "created", "deleted"}


def main():
    src, out = sys.argv[1], sys.argv[2]
    full = set()
    if "--full" in sys.argv:
        full = set(sys.argv[sys.argv.index("--full") + 1].split(","))
    d = json.load(open(src, encoding="utf-8"))
    lines = []
    for k, v in d.items():
        s = json.dumps(v, separators=(",", ":"))
        if k in SKIP and k not in full:
            n = len(v) if hasattr(v, "__len__") else 1
            lines.append("%s: <%s, %d items, %d chars>" % (k, type(v).__name__, n, len(s)))
            continue
        if len(s) > 1500 and k not in full:
            s = s[:1500] + " ...(%d chars)" % len(s)
        lines.append("%s: %s" % (k, s))
    warn = [x for x in d.get("log", []) if "warn" in x.lower() or "skip" in x.lower()]
    lines.append("log lines with warn/skip: %d" % len(warn))
    lines.extend("  " + x[:400] for x in warn[:60])
    open(out, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("wrote", out, len(lines), "lines")


if __name__ == "__main__":
    main()
