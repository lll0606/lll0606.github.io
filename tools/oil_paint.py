"""Turn a photo into a soft oil-painting portrait for the website.

Usage:
    python3 tools/oil_paint.py my_photo.jpg assets/img/portrait.jpg

Optional flags:
    --size 900       longest side of the output in pixels
    --radius 6       brush size (bigger = more painterly, fewer details)
    --warmth 0.06    how much to warm up the colours (0 = no change)
"""
import argparse

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
from scipy.ndimage import gaussian_filter, rotate, sobel, uniform_filter


def kuwahara(img, r):
    """Anisotropy-free Kuwahara filter. Gives flat, brush-like colour patches."""
    img = img.astype(np.float64)
    lum = img.mean(axis=2)
    sig = r / 2.0
    mean_l = gaussian_filter(lum, sig)
    var_l = gaussian_filter(lum**2, sig) - mean_l**2
    means = [gaussian_filter(img[..., c], sig) for c in range(3)]
    means = np.stack(means, axis=-1)

    h = r // 2 + 1
    shifts = [(-h, -h), (-h, h), (h, -h), (h, h)]
    best_var = np.full(lum.shape, np.inf)
    # soft blend of the four sectors, weighted by low variance (smooth strokes, no blocks)
    num = np.zeros_like(img)
    den = np.zeros(lum.shape)
    for dy, dx in shifts:
        v = np.roll(var_l, (dy, dx), axis=(0, 1))
        m = np.roll(means, (dy, dx), axis=(0, 1))
        w = 1.0 / (1.0 + np.maximum(v, 0) ** 2 / 400.0)
        num += m * w[..., None]
        den += w
    out = num / den[..., None]
    return np.clip(out, 0, 255).astype(np.uint8)


def brush_strokes(lum, n_angles=8, length=7.0, seed=1):
    """Elongated noise that follows the edges of the image, like brush marks."""
    rng = np.random.default_rng(seed)
    h, w = lum.shape
    g = gaussian_filter(lum.astype(np.float64), 3)
    gx, gy = sobel(g, axis=1), sobel(g, axis=0)
    # structure tensor gives a calm, smoothly varying stroke direction
    s = max(h, w) / 60.0
    jxx, jyy, jxy = gaussian_filter(gx * gx, s), gaussian_filter(gy * gy, s), gaussian_filter(gx * gy, s)
    grad_angle = 0.5 * np.degrees(np.arctan2(2 * jxy, jxx - jyy))
    # strokes run along edges, so perpendicular to the gradient
    theta = (grad_angle + 90.0) % 180.0
    pad = int(0.25 * max(h, w))
    noise = rng.normal(0, 1, (h + 2 * pad, w + 2 * pad))
    out = np.zeros((h, w))
    best = np.full((h, w), np.inf)
    for i in range(n_angles):
        ang = i * 180.0 / n_angles
        r = rotate(noise, ang, reshape=False, order=1, mode="reflect")
        r = gaussian_filter(r, (0.9, length))
        r = rotate(r, -ang, reshape=False, order=1, mode="reflect")[pad:pad + h, pad:pad + w]
        r = r / (r.std() + 1e-9)
        d = np.abs(((theta - ang + 90) % 180) - 90)
        m = d < best
        best[m] = d[m]
        out[m] = r[m]
    return gaussian_filter(out, 0.6)


def canvas_texture(shape, seed=3):
    rng = np.random.default_rng(seed)
    noise = rng.normal(0, 1, shape[:2])
    tex = uniform_filter(noise, 2)
    weave = (np.sin(np.arange(shape[1]) * 1.7)[None, :] + np.sin(np.arange(shape[0]) * 1.7)[:, None]) * 0.15
    tex = tex + weave
    tex = (tex - tex.min()) / (tex.max() - tex.min())
    return tex


def main():
    p = argparse.ArgumentParser()
    p.add_argument("src")
    p.add_argument("dst")
    p.add_argument("--size", type=int, default=900)
    p.add_argument("--radius", type=int, default=5)
    p.add_argument("--warmth", type=float, default=0.06)
    a = p.parse_args()

    im = ImageOps.exif_transpose(Image.open(a.src)).convert("RGB")
    im.thumbnail((a.size, a.size), Image.LANCZOS)

    # two passes: a broad one for big strokes, a small one to keep the face readable
    orig = np.asarray(im)
    base = kuwahara(orig, a.radius)
    base = kuwahara(base, max(2, a.radius // 2))
    # bring back a little of the original so the face stays recognisable
    base = (0.82 * base + 0.18 * orig).astype(np.uint8)
    painted = Image.fromarray(base)

    painted = ImageEnhance.Color(painted).enhance(1.15)
    painted = ImageEnhance.Contrast(painted).enhance(1.05)
    painted = painted.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))

    arr = np.asarray(painted).astype(np.float64)
    if a.warmth:
        arr[..., 0] *= 1 + a.warmth
        arr[..., 2] *= 1 - a.warmth
    strokes = brush_strokes(arr.mean(axis=2), length=max(4.0, a.radius * 1.3))
    arr = arr * (1 + 0.03 * strokes[..., None])
    tex = canvas_texture(arr.shape)
    arr = arr * (0.95 + 0.07 * tex[..., None])
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    out.save(a.dst, quality=88, optimize=True)
    print("saved", a.dst, out.size)


if __name__ == "__main__":
    main()
