"""Lay out a car's seven review shots as the fixed review sheet: python review_sheet.py <review_dir> [out.jpg]

Rows: front three-quarter | rear three-quarter; side | front at eye level; open front three-quarter | open rear
three-quarter; open side. Each shot 640 x 400 (render_review.py --both writes them).
"""
import sys
from pathlib import Path

import cv2
import numpy as np

d = Path(sys.argv[1])
out = sys.argv[2] if len(sys.argv) > 2 else str(d / "sheet.jpg")
names = ["front-three-quarter", "rear-three-quarter", "side", "front-eye-level",
         "open-front-three-quarter", "open-rear-three-quarter", "open-side"]
ims = [cv2.resize(cv2.imread(str(d / f"{n}.png")), (640, 400)) for n in names] + [np.zeros((400, 640, 3), np.uint8)]
cv2.imwrite(out, np.vstack([np.hstack(ims[i:i + 2]) for i in range(0, 8, 2)]))
print(out)
