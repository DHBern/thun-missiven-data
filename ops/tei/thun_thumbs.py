"""Thumbnails of the Thun letters for the viewer, made on tei from the share.

Since 14.12.2026 files.transkribus.eu refuses anonymous IIIF requests (403), so the
viewer takes its images from tei (ops/tei/nginx-thun-missiven-images.conf): the
originals as they are, and these thumbnails, 200 px wide, named by the Transkribus
image id (tk) that the viewer already has for every page.

    python3 thun_thumbs.py images.tsv            # readings/images.tsv of the repo

Writes /mnt/wbkolleg_dh_1/tei/datasets/thun-missiven-images/thumbs/<tk>.jpg and
skips those already there, so a second run only fills gaps. Needs Pillow.
"""
import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path("/mnt/wbkolleg_dh_1/tei/datasets/thun-missiven-images")
WIDTH = 200


def one(row):
    key, tk = row["key"], row["tk"]
    if not tk:
        return "no tk"
    out = ROOT / "thumbs" / f"{tk}.jpg"
    if out.exists():
        return "kept"
    src = ROOT / "originals" / key.rsplit("_p", 1)[0] / f"{key}.jpg"
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((WIDTH, WIDTH * 4))
        tmp = out.with_suffix(".tmp")
        im.save(tmp, "JPEG", quality=82, optimize=True)
        tmp.rename(out)
    return "made"


def main():
    rows = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"), delimiter="\t"))
    (ROOT / "thumbs").mkdir(exist_ok=True)
    counts = {}
    with ThreadPoolExecutor(8) as pool:
        for r in pool.map(one, rows):
            counts[r] = counts.get(r, 0) + 1
    print(len(rows), "pages:", counts)


if __name__ == "__main__":
    main()
