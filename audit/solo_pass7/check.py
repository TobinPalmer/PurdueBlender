"""Compare the solo index with committed reviews and Git LFS pointers, even in a sparse checkout."""
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def git(*args, data=None):
    return subprocess.check_output(["git", *args], cwd=ROOT, input=data)


def read_blobs(paths):
    from io import BytesIO

    query = "".join(f"HEAD:{p}\n" for p in paths)
    stream = BytesIO(git("cat-file", "--batch", data=query.encode()))
    for path in paths:
        header = stream.readline().split()
        if len(header) != 3 or header[1] != b"blob":
            raise ValueError(f"Missing blob at HEAD: {path}")
        yield path, stream.read(int(header[2]))
        if stream.read(1) != b"\n":
            raise ValueError(f"Unexpected batch output after {path}")


def check():
    files = set(git("ls-tree", "-r", "--name-only", "HEAD", "audit").decode().splitlines())
    latest = {}
    for path in files:
        match = re.fullmatch(r"audit/([^/]+)/second_pass/review_r(\d+)/result.json", path)
        if match:
            name, rev = match.groups()
            latest[name] = max(latest.get(name, (-1, "")), (int(rev), path))

    below = {}
    for path, raw in read_blobs([p for _, p in latest.values()]):
        record = json.loads(raw)
        exterior = record.get("exterior_score", record.get("score"))
        interior = record.get("interior_score")
        if interior is None and isinstance(record.get("interior"), dict):
            interior = record["interior"].get("score")
        if any(float(v) < 7 for v in (exterior, interior) if v is not None):
            below[path] = (round(float(exterior), 6), round(float(interior), 6))

    rows = []
    index = Path(__file__).with_name("README.md").read_text(encoding="utf-8")
    for line in index.splitlines():
        if not line.startswith("| ["):
            continue
        notes, review, probe = re.findall(r"\]\(\.\./\.\./([^)]+)\)", line)
        fields = [s.strip() for s in line.split("|")]
        name = notes.split("/")[1]
        stem = "zeta_tau_alpha" if name == "massing_zeta_tau_alpha_af8a443" else name
        model = f"modular/buildings/{stem}.blend"
        folder = notes.rsplit("/", 1)[0]
        views = [p for p in files if p.startswith(folder + "/") and p.endswith(".png")
                 and not p.endswith("/labels.png")]
        old = (float(fields[2].split("]")[0][1:]), float(fields[3]))
        if (notes not in files or below.pop(review, None) != old or
                len(views) != int(fields[7]) or probe != folder + "/probe.json" or
                review.split("/")[1] != name):
            raise ValueError(f"Stale review, evidence link or view count for {name}")
        rows.append((model, probe, fields, len(views)))
    if below:
        raise ValueError(f"Uncovered sub-7 reports: {sorted(below)}")

    blobs = dict(read_blobs([p for model, probe, _, _ in rows for p in (model, probe)]))
    for model, probe, fields, _ in rows:
        record = json.loads(blobs[probe])
        sha = record["sha256"]
        if (f"oid sha256:{sha}".encode() not in blobs[model].splitlines()
                or sha[:12] not in fields[6] or record["version"] != "5.3.1"
                or any(record[k] for k in ("libraries", "external", "invalid"))
                or record["min_z"] < -0.001):
            raise ValueError(f"Unmatched or failed reopen: {model}")
        scores = (float(fields[4]), float(fields[5]))
        if min(scores) < 7:
            raise ValueError(f"Below solo target: {model}")
        solo = probe.replace("/probe.json", "/solo.json")
        if solo in files:
            assessment = json.loads(next(read_blobs([solo]))[1])
            if (assessment["sha256"] != sha or assessment["independent"] is not False
                    or (assessment["exterior"], assessment["interior"]) != scores):
                raise ValueError(f"Conflicting solo assessment: {model}")
    print(f"{len(latest)} review IDs, {len(rows)} historical sub-7 reports, "
          f"{len(rows)} matching revised assets, {sum(row[3] for row in rows)} views.")


if __name__ == "__main__":
    check()
