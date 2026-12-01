"""Lay review shots beside their matching photos, for a checkpoint report: python side_by_side.py <out.jpg> <render>=<photo> [...]

Each pair is one row: the render left, the photo right, both fitted into 800 x 500 on a dark ground without stretching.
"""
import sys

import cv2
import numpy as np


def fit(path, w=800, h=500):
    im = cv2.imread(path)
    s = min(w / im.shape[1], h / im.shape[0])
    im = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)), interpolation=cv2.INTER_AREA)
    out = np.full((h, w, 3), 24, np.uint8)
    y, x = (h - im.shape[0]) // 2, (w - im.shape[1]) // 2
    out[y:y + im.shape[0], x:x + im.shape[1]] = im
    return out


rows = [np.hstack([fit(a), fit(b)]) for a, b in (p.split("=") for p in sys.argv[2:])]
cv2.imwrite(sys.argv[1], np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])
print(sys.argv[1])
