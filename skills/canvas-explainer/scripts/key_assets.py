"""Chroma-key magenta (#FF00FF) illustration renders into transparent, trimmed PNGs for the asset library.

  python key_assets.py <in_dir_or_files...> --out <assets/characters> [--size 512]
File names like dev_neutral_1796954857074.jpg become dev_neutral.png (timestamp suffix stripped).
"""
import argparse, glob, os, re
import numpy as np
from PIL import Image


def key(path, out_dir, size):
    im = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    m = np.minimum(r, b) - g                     # magenta strength
    alpha = 1 - np.clip((m - 40) / (150 - 40), 0, 1)
    # despill on semi transparent / fringe pixels
    spill = np.clip(np.minimum(r, b) - g, 0, None) * (1 - alpha)
    r2 = np.clip(r - spill, 0, 255); b2 = np.clip(b - spill, 0, 255)
    rgba = np.dstack([r2, g, b2, alpha * 255]).astype(np.uint8)
    img = Image.fromarray(rgba, 'RGBA')
    # remove isolated noise: alpha below 0.12 -> 0
    a = np.asarray(img)[..., 3].copy(); a[a < 30] = 0
    img.putalpha(Image.fromarray(a))
    bbox = img.getbbox()
    if bbox:
        pad = 6; bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad), min(img.width, bbox[2] + pad), min(img.height, bbox[3] + pad))
        img = img.crop(bbox)
    img.thumbnail((size, size), Image.LANCZOS)
    name = re.sub(r'_\d{10,}$', '', os.path.splitext(os.path.basename(path))[0])
    out = os.path.join(out_dir, name + '.png'); img.save(out)
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('inputs', nargs='+'); ap.add_argument('--out', required=True); ap.add_argument('--size', type=int, default=512)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    files = []
    for i in a.inputs:
        files += glob.glob(os.path.join(i, '*.jpg')) + glob.glob(os.path.join(i, '*.png')) if os.path.isdir(i) else glob.glob(i)
    for f in files:
        print(key(f, a.out, a.size))
