"""Convert rendered figure PNGs to WebP for the project page.
Usage: python3 -I optimize_figs.py <png_dir> <out_dir>"""
import sys, os, glob
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
LOSSY = {"platform"}          # photo-dominated figure -> lossy WebP
for p in sorted(glob.glob(os.path.join(src, "*.png"))):
    name = os.path.splitext(os.path.basename(p))[0]
    im = Image.open(p).convert("RGB")
    dst = os.path.join(out, name + ".webp")
    if name in LOSSY:
        im.save(dst, "WEBP", quality=90, method=6)
    else:
        im.save(dst, "WEBP", lossless=True, method=6)
    print(f"{name:24s} {im.size[0]}x{im.size[1]}  {os.path.getsize(dst)/1024:.0f} KB")
