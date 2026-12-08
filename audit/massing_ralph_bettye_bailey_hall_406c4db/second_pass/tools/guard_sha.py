# Fail-closed guard step for queued driver jobs (no sleeping, no waiting).
# Usage (driver step argv): <abs file> <expected sha256> [<abs file> <expected sha256> ...]
# Raises unless every file's SHA-256 equals its expected value, so a queued job can never
# render or overwrite the wrong revision, or build from edited builder files. A placeholder
# expected value always fails.
import hashlib, sys

a = sys.argv[sys.argv.index('--') + 1:]
if len(a) < 2 or len(a) % 2:
    raise RuntimeError('GUARD_SHA needs <file> <sha256> pairs, got %r' % (a,))
for path, want in zip(a[0::2], a[1::2]):
    want = want.strip().lower()
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    got = h.hexdigest()
    print('GUARD_SHA got %s want %s file %s' % (got, want, path), flush=True)
    if got != want:
        raise RuntimeError('GUARD_SHA mismatch for %s: want %s got %s' % (path, want, got))
print('GUARD_SHA OK (%d files)' % (len(a) // 2), flush=True)
