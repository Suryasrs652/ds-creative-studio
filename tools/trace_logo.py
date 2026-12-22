"""Trace assets/logo-mark-black.png into smooth outlines for the 3D logo (src/world/logo.js).
Run only when the logo artwork changes: python tools/trace_logo.py"""
import json
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
UP = 4  # trace at 4x for sub-pixel edges


def smooth(c, step=7.0, sigma=7.0, turn=38):
    """Keep true corners sharp, smooth everything between them, and resample evenly (units: logo pixels)."""
    c = c.astype(float)
    seg = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([c, c[:1]]), axis=0).T))]
    n = int(seg[-1])  # one sample per pixel of outline
    at = np.linspace(0, seg[-1], n, endpoint=False)
    loop = np.vstack([c, c[:1]])
    p = np.c_[np.interp(at, seg, loop[:, 0]), np.interp(at, seg, loop[:, 1])]
    w = 12
    a, b = p - np.roll(p, w, 0), np.roll(p, -w, 0) - p
    ang = np.degrees(np.abs(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))))
    corners = [i for i in range(n) if ang[i] > turn and ang[i] == max(ang[(i + np.arange(-w, w + 1)) % n])]
    corners = [i for k, i in enumerate(corners) if k == 0 or i - corners[k - 1] > w]
    out = []
    for k, i in enumerate(corners):
        j = corners[(k + 1) % len(corners)]
        run = p[np.arange(i, j + (n if j <= i else 0) + 1) % n]
        m = len(run)
        r = int(sigma * 3)
        # reflect through the end points so the corners stay exactly where they are
        pad = np.vstack([2 * run[0] - run[1:r + 1][::-1], run, 2 * run[-1] - run[-r - 1:-1][::-1]]) if m > r + 1 else run
        if m > r + 1:
            g = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sigma ** 2))
            g /= g.sum()
            run = np.c_[np.convolve(pad[:, 0], g, "valid"), np.convolve(pad[:, 1], g, "valid")]
        out.append(run[np.linspace(0, m - 1, max(2, round(m / step) + 1)).round().astype(int)][:-1])
    return np.vstack(out), len(corners)


a = cv2.imread(str(ROOT / "assets/logo-mark-black.png"), cv2.IMREAD_UNCHANGED)[:, :, 3]
a = cv2.copyMakeBorder(a, 10, 10, 10, 10, cv2.BORDER_CONSTANT)
big = cv2.GaussianBlur(cv2.resize(a, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC), (0, 0), 2)
ink = (big > 127).astype(np.uint8)
hull = np.zeros_like(ink)  # the D's outer shape is convex, so its hull is the whole letter
cv2.fillConvexPoly(hull, cv2.convexHull(cv2.findNonZero(ink)), 1)
gap = cv2.morphologyEx(hull & (1 - ink), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))


def outlines(mask, least):
    cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return [smooth(c[:, 0] / UP) for c in cs if cv2.contourArea(c) > least * UP * UP]


D, S = outlines(ink, 500), outlines(gap, 5000)
x, y, w, h = [v / UP for v in cv2.boundingRect(ink)]
norm = lambda c: [round(float(v), 4) for q in c for v in ((q[0] - x - w / 2) / h, 1 - (q[1] - y) / h)]
data = {"D": [norm(c) for c, _ in D], "S": [norm(c) for c, _ in S]}
(ROOT / "src/world/logo.js").write_text(
    "// Outlines of the DS mark, height 1, standing on y = 0. Made by tools/trace_logo.py from assets/logo-mark-black.png\n"
    "export default " + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8")
print("D", [(len(c), k) for c, k in D], "S", [(len(c), k) for c, k in S])

# how closely the smoothed outline matches the artwork
chk = np.zeros_like(ink)
for c, _ in D:
    cv2.fillPoly(chk, [np.round(c * UP).astype(np.int32)], 1)
print(f"differs from the artwork on {100 * (chk != ink).sum() / ink.sum():.2f}% of its area")
