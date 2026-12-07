"""Shared helpers: render the registered 2016 Potter plan pages in the asset-local frame.

Registration (fitted in the second pass, see audit/potter_engineering/second_pass/HANDOFF.md):
    x_local = tx - s * y_pdf ;  y_local = ty - s * x_pdf   (PDF points, 0-based page index)
The mezzanine page reuses the first-floor transform and the penthouse page the third-floor transform
(the auto-fitted entries for those two pages are wrong; see discrepancy_checklist.md).
Plain Python (fitz + numpy + PIL); no Blender needed.
"""
import os
import warnings

warnings.filterwarnings("ignore")
import fitz  # noqa: E402
import numpy as np  # noqa: E402

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
PDF = os.path.join(REPO, "research", "second_pass", "buildings", "potter_engineering", "sources", "potter_study.pdf")

REG = {
    "basement": dict(page=51, s=0.1665, tx=112.59, ty=77.18),
    "mezzanine": dict(page=52, s=0.1665, tx=112.19, ty=76.98),
    "first": dict(page=53, s=0.1665, tx=112.19, ty=76.98),
    "second": dict(page=54, s=0.1675, tx=113.07, ty=77.09),
    "third": dict(page=55, s=0.1675, tx=113.47, ty=77.09),
    "penthouse": dict(page=56, s=0.1675, tx=113.47, ty=77.09),
}

_doc = None


def doc():
    global _doc
    if _doc is None:
        _doc = fitz.open(PDF)
    return _doc


def local_to_pdf(floor, x, y):
    r = REG[floor]
    return (r["ty"] - y) / r["s"], (r["tx"] - x) / r["s"]


def pdf_to_local(floor, xp, yp):
    r = REG[floor]
    return r["tx"] - r["s"] * yp, r["ty"] - r["s"] * xp


def local_raster(floor, x0, x1, y0, y1, pxm=40.0):
    """RGB uint8 array, row 0 = north edge (y1), column 0 = west edge (x0), pxm pixels per metre."""
    r = REG[floor]
    s = r["s"]
    page = doc()[r["page"]]
    xa, ya = local_to_pdf(floor, x1, y1)
    xb, yb = local_to_pdf(floor, x0, y0)
    clip = fitz.Rect(min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb))
    zoom = pxm * s * 1.25
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=False)
    src = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
    W = int(round((x1 - x0) * pxm))
    H = int(round((y1 - y0) * pxm))
    xs = x0 + (np.arange(W) + 0.5) / pxm
    ys = y1 - (np.arange(H) + 0.5) / pxm
    X, Y = np.meshgrid(xs, ys)
    XP, YP = local_to_pdf(floor, X, Y)
    U = np.clip(((XP - clip.x0) * zoom).astype(int), 0, pix.width - 1)
    V = np.clip(((YP - clip.y0) * zoom).astype(int), 0, pix.height - 1)
    return src[V, U]


def words_local(floor):
    """PDF text words mapped to local frame: list of (x0, y0, x1, y1, text)."""
    page = doc()[REG[floor]["page"]]
    out = []
    for w in page.get_text("words"):
        xa, ya = pdf_to_local(floor, w[0], w[1])
        xb, yb = pdf_to_local(floor, w[2], w[3])
        out.append((min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb), w[4]))
    return out
