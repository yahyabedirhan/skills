"""Lay a car's closed review shots beside the bar car's and the car's own photos, row by row.

Usage: python beside_bar.py <out.jpg> <review_dir> <bar_review_dir | -> <photo_front3q> <photo_rear3q> <photo_side> <photo_front>
Columns: this car | the bar car | the car's photo. Each cell 560 x 350.
Pass `-` for the bar car's folder when a fleet has no bar car yet: the sheet then has two columns.
Both review folders hold the shots that render_review.py writes.
"""
import sys
from pathlib import Path

import cv2
import numpy as np

VIEWS = ["front-three-quarter", "rear-three-quarter", "side", "front-eye-level"]
W, H = 560, 350


def fit(path, w=W, h=H):
    im = cv2.imread(str(path))
    if im is None:
        from PIL import Image
        im = cv2.cvtColor(np.array(Image.open(path).convert("RGB")), cv2.COLOR_RGB2BGR)
    s = min(w / im.shape[1], h / im.shape[0])
    im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)), interpolation=cv2.INTER_AREA)
    out = np.full((h, w, 3), 24, np.uint8)
    y, x = (h - im.shape[0]) // 2, (w - im.shape[1]) // 2
    out[y:y + im.shape[0], x:x + im.shape[1]] = im
    return out


if len(sys.argv) != 8:
    raise SystemExit(__doc__)
out, rd, bar, photos = sys.argv[1], Path(sys.argv[2]), sys.argv[3], sys.argv[4:8]
titles = ["this car", "photo"] if bar == "-" else ["this car", "the bar car", "photo"]
rows = []
for v, p in zip(VIEWS, photos):
    cells = [fit(rd / f"{v}.png")] + ([] if bar == "-" else [fit(Path(bar) / f"{v}.png")]) + [fit(p)]
    rows.append(np.hstack(cells))
head = np.full((40, W * len(titles), 3), 24, np.uint8)
for i, t in enumerate(titles):
    cv2.putText(head, t, (i * W + 12, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (230, 230, 230), 2, cv2.LINE_AA)
cv2.imwrite(out, np.vstack([head] + rows), [cv2.IMWRITE_JPEG_QUALITY, 86])
print(out)
