"""Draw a Turkish number plate as a texture: the shared plate of every car project.

Usage:
    python tools/plate.py "<number>" <out.png> [--px-per-mm 4]

The number is written with spaces between its groups, such as "34 TKB 47".
It writes <out.png>, the colour, and <out>-height.png, the embossing as a grey height map.
The image is the whole plate, so its UVs are the unit square.

The layout, in millimetres, measured on a head-on photo of a taxi's plate and scaled by the plate's 520 x 110 mm:
- a black line 3 wide, 1 in from the edge, with rounded corners;
- a blue band 40 wide on the left inside the frame, with a white TR 20 high at its foot;
- black characters 80 high, each about 37 wide with a 12 stroke, 10 apart inside a group;
- the first character 13 from the band, the last 10 from the frame, and the groups spread evenly between them.

The typeface is D-DIN Condensed Bold by Datto, an open DIN 1451 clone under the SIL Open Font License 1.1
(`fonts/D-DINCondensed-Bold.otf`, licence in `fonts/D-DIN-LICENSE.txt`), with each glyph fitted to the measured width.
An Istanbul taxi's number is 34, then T with two more letters, then two digits.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W_MM, H_MM = 520, 110
FRAME, BAND, CHAR_H, CHAR_W, GAP = 4, 40, 80, 37, 10
LEFT_PAD, RIGHT_PAD, STROKE = 13, 10, 12
NARROW = {"1": 20, "I": 12}
BLUE, WHITE, BLACK = (0, 51, 160), (244, 244, 240), (16, 16, 18)
FONT = Path(__file__).resolve().parent / "fonts" / "D-DINCondensed-Bold.otf"
if not FONT.exists():  # a project's copy of the tool: point CAR_KIT at the shared kit's folder
    import os
    FONT = Path(os.environ.get("CAR_KIT", ".")) / "fonts" / "D-DINCondensed-Bold.otf"


def glyph(ch, font, w, h, stroke_px):
    """One character as a mask w x h pixels, its strokes brought back to the plate's stroke after the fit."""
    x0, y0, x1, y1 = font.getbbox(ch)
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).text((-x0, -y0), ch, font=font, fill=255)
    squeeze = w / (m.width * h / m.height)
    m = m.resize((w, h), Image.LANCZOS)
    stem = font.getbbox("I")[2] - font.getbbox("I")[0]
    stem_px = stem * h / (y1 - y0) * squeeze  # the vertical strokes after the fit
    grow = int(round((stroke_px - stem_px) / 2))
    if grow > 0:  # widen sideways only: the fit does not thin the horizontal strokes
        pad = Image.new("L", (w + 2 * grow, h), 0)
        pad.paste(m, (grow, 0))
        wide = pad
        for dx in range(-grow, grow + 1):
            wide = ImageChops.lighter(wide, ImageChops.offset(pad, dx, 0))
        m = wide.resize((w, h), Image.LANCZOS)
    return m


def draw(number, s):
    px = lambda mm: int(round(mm * s))
    W, H = px(W_MM), px(H_MM)
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)
    f = px(FRAME)
    d.rounded_rectangle([px(1), px(1), W - px(1) - 1, H - px(1) - 1], radius=px(6), fill=BLACK)  # the black line, 1 in from the edge
    d.rounded_rectangle([f, f, W - f - 1, H - f - 1], radius=px(5), fill=WHITE)
    band = Image.new("RGB", (W, H), BLUE)
    bm = Image.new("L", (W, H), 0)
    ImageDraw.Draw(bm).rounded_rectangle([f, f, W - f - 1, H - f - 1], radius=px(5), fill=255)
    ImageDraw.Draw(bm).rectangle([f + px(BAND), 0, W, H], fill=0)
    img.paste(band, (0, 0), bm)
    small = ImageFont.truetype(str(FONT), px(27))
    tb = d.textbbox((0, 0), "TR", font=small)
    d.text((f + px(BAND) / 2 - (tb[2] - tb[0]) / 2 - tb[0], H - f - px(12) - tb[3]), "TR", font=small, fill=(255, 255, 255))

    font = ImageFont.truetype(str(FONT), 400)
    groups = number.split()
    widths = [[NARROW.get(c, CHAR_W) for c in g] for g in groups]
    used = sum(sum(w) + GAP * (len(w) - 1) for w in widths)
    x_lo, x_hi = FRAME + BAND + LEFT_PAD, W_MM - FRAME - RIGHT_PAD
    spread = (x_hi - x_lo - used) / max(1, len(groups) - 1)
    fit = 1.0
    if spread < 2 * GAP:  # a long number: keep the group gaps readable and narrow the characters instead
        spread = 2 * GAP
        fit = (x_hi - x_lo - spread * (len(groups) - 1)) / used
    height = Image.new("L", (W, H), 0)
    hd = ImageDraw.Draw(height)
    hd.rounded_rectangle([0, 0, W - 1, H - 1], radius=px(7), fill=255)
    hd.rounded_rectangle([f, f, W - f - 1, H - f - 1], radius=px(5), fill=0)
    x = x_lo
    top = px((H_MM - CHAR_H) / 2)
    for g, ws in zip(groups, widths):
        for c, w in zip(g, ws):
            m = glyph(c, font, px(w * fit), px(CHAR_H), px(STROKE * fit))
            img.paste(Image.new("RGB", m.size, BLACK), (px(x), top), m)
            height.paste(255, (px(x), top), m)
            x += (w + GAP) * fit
        x += spread - GAP * fit
    return img, height.filter(ImageFilter.GaussianBlur(s * 0.8))


if __name__ == "__main__":
    a = sys.argv[1:]
    s = float(a[a.index("--px-per-mm") + 1]) if "--px-per-mm" in a else 4.0
    out = Path(a[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    img, hgt = draw(a[0], s)
    img.save(out)
    hgt.save(out.with_name(out.stem + "-height.png"))
    print(f"wrote {out} ({img.width} x {img.height}) and its height map for {a[0]}")
