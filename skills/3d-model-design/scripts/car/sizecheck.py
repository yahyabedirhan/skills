"""Print each image URL's pixel size, without saving it: python3 sizecheck.py <url> ..."""
import io, sys, urllib.request
from PIL import Image
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36"}
for u in sys.argv[1:]:
    try:
        b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        w, h = Image.open(io.BytesIO(b)).size
        print(f"{max(w, h):5d} {w}x{h} {len(b) // 1024} KB {u[:110]}")
    except Exception as e:
        print("  err", str(e)[:40], u[:110])
