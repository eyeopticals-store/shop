#!/usr/bin/env python3
"""Light copies of the product photos for the store page.

For every photo used by a visible product, write t/<file name>.webp
(up to 750 px wide). The original photo is only read, never changed or deleted. The store page
shows t/<name>.webp and falls back to the original when a copy is missing.
"""
import io, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps

WIDTH, QUALITY = 750, 82
SB_URL, SB_KEY = os.environ["SB_URL"], os.environ["SB_KEY"]
STORAGE = SB_URL + "/storage/v1/object/public/products/"
PAGES = "https://eyeopticals-store.github.io/shop/products/"
SAFE = re.compile(r"^[A-Za-z0-9_-][A-Za-z0-9._-]*\.(jpe?g|png|webp)$", re.I)


def get(url, headers=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=60) as r:
        return r.read()


def make(data, out):
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGB", im.size, "white")
        bg.paste(im, mask=im.split()[3])
        im = bg
    im = im.convert("RGB")
    if im.width > WIDTH:
        im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
    im.save(out, "WEBP", quality=QUALITY, method=6)


def one(url):
    if url.startswith(STORAGE):
        name = url[len(STORAGE):]
    elif url.startswith(PAGES):
        name = url[len(PAGES):]
    else:
        return "skip", 0, 0
    if not SAFE.match(name):
        return "skip", 0, 0
    out = "t/" + name.rsplit(".", 1)[0] + ".webp"
    if os.path.exists(out):
        return "have", 0, 0
    try:
        data = open("products/" + name, "rb").read() if url.startswith(PAGES) else get(url)
        make(data, out)
        return "new", len(data), os.path.getsize(out)
    except Exception as e:
        print("failed:", name, e, file=sys.stderr)
        return "fail", 0, 0


def main():
    os.makedirs("t", exist_ok=True)
    h = {"apikey": SB_KEY, "Authorization": "Bearer " + SB_KEY}
    rows = json.loads(get(SB_URL + "/rest/v1/products?select=image_url,images&limit=5000", h))
    urls = sorted({u for r in rows for u in [r["image_url"], *(r["images"] or [])] if u})
    with ThreadPoolExecutor(6) as ex:
        res = list(ex.map(one, urls))
    n = {k: sum(r[0] == k for r in res) for k in ("new", "have", "skip", "fail")}
    a, b = sum(r[1] for r in res), sum(r[2] for r in res)
    print(f"photos: {len(urls)}  {n}  originals {a/1048576:.1f} MB -> light copies {b/1048576:.1f} MB")
    if urls and n["fail"] > len(urls) // 10:
        sys.exit(1)


if __name__ == "__main__":
    main()
