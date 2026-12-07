"""Print matching lines (with numbers) of text files: python grep.py REGEX FILE [FILE...] [--ctx N]"""
import re
import sys


def main():
    args = sys.argv[1:]
    ctx = 0
    if "--ctx" in args:
        i = args.index("--ctx")
        ctx = int(args[i + 1])
        del args[i:i + 2]
    rx = re.compile(args[0], re.I)
    for fn in args[1:]:
        lines = open(fn, encoding="utf-8", errors="replace").read().splitlines()
        hits = [i for i, l in enumerate(lines) if rx.search(l)]
        shown = set()
        for i in hits:
            for j in range(max(0, i - ctx), min(len(lines), i + ctx + 1)):
                if j not in shown:
                    shown.add(j)
                    print("%s:%d: %s" % (fn.split("\\")[-1].split("/")[-1], j + 1, lines[j][:220]))
            if ctx:
                print("--")


if __name__ == "__main__":
    main()
