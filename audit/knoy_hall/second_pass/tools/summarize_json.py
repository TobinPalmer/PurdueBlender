"""Compact summary of a large JSON log (build_log.json etc.).

    python summarize_json.py <file.json> [--full key1,key2]

Prints every top-level key with its type/size; lists of dicts are grouped by
their 'reason' (or 'kind') field; keys named with --full (default warnings,
untouched, missing, errors) are printed item by item (truncated).
"""
import collections
import json
import sys


def main():
    p = sys.argv[1]
    full = {"warnings", "untouched", "missing", "errors", "orphaned_children"}
    if "--full" in sys.argv:
        full |= set(sys.argv[sys.argv.index("--full") + 1].split(","))
    with open(p, "r", encoding="utf-8") as f:
        d = json.load(f)
    for k, v in d.items():
        if isinstance(v, list):
            print("%s: list[%d]" % (k, len(v)))
            if k in full:
                for x in v[:60]:
                    print("    " + json.dumps(x)[:240])
                continue
            if v and isinstance(v[0], dict):
                c = collections.Counter(str(x.get("reason", x.get("kind", "")))[:110] for x in v)
                for r, n in c.most_common(10):
                    print("    %4d x %s" % (n, r))
            else:
                print("    " + json.dumps(v[:50])[:700])
        elif isinstance(v, dict):
            s = json.dumps(v)
            print("%s: dict[%d] %s" % (k, len(v), s[:900] if k not in full else s[:4000]))
        else:
            print("%s: %s" % (k, str(v)[:300]))


if __name__ == "__main__":
    main()
