"""Процедурна «аерофотозйомка» для демонстрації без сторонніх файлів.

Генерує велику карту місцевості (трава, річка, дорога, будинки, дерева),
а потім «камеру БПЛА», що пролітає над нею, — послідовність кадрів.
"""

import numpy as np
from PIL import Image, ImageDraw


def _smooth_noise(h, w, scale, rng):
    small = rng.random((max(2, h // scale), max(2, w // scale)))
    img = Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
    return np.asarray(img, dtype=np.float64) / 255.0


def make_map(width=2400, height=1400, seed=7) -> Image.Image:
    rng = np.random.default_rng(seed)

    # Трава: кілька октав шуму
    n = (0.5 * _smooth_noise(height, width, 120, rng)
         + 0.3 * _smooth_noise(height, width, 30, rng)
         + 0.2 * _smooth_noise(height, width, 6, rng))
    base = np.stack([60 + 50 * n, 110 + 70 * n, 40 + 30 * n], axis=-1)
    img = Image.fromarray(base.clip(0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)

    # Річка
    xs = np.arange(0, width + 20, 20)
    ys = height * 0.25 + 120 * np.sin(xs / 260.0) + 40 * np.sin(xs / 90.0)
    d.line(list(zip(xs.tolist(), ys.tolist())), fill=(50, 90, 150), width=70, joint="curve")
    d.line(list(zip(xs.tolist(), (ys - 8).tolist())), fill=(80, 130, 190), width=25, joint="curve")

    # Діагональна дорога з розміткою
    p0, p1 = (-100, height + 100), (width + 100, 200)
    d.line([p0, p1], fill=(90, 90, 95), width=90)
    d.line([p0, p1], fill=(110, 110, 115), width=70)
    L = np.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L
    for t in np.arange(0, L, 70):
        a = (p0[0] + ux * t, p0[1] + uy * t)
        b = (a[0] + ux * 35, a[1] + uy * 35)
        d.line([a, b], fill=(235, 235, 235), width=6)

    # Будинки
    roof_colors = [(170, 60, 50), (140, 140, 150), (190, 110, 60), (90, 70, 60), (200, 200, 205)]
    for _ in range(70):
        x, y = rng.integers(0, width - 120), rng.integers(0, height - 120)
        w, h = rng.integers(40, 110), rng.integers(40, 90)
        c = roof_colors[rng.integers(len(roof_colors))]
        d.rectangle([x + 6, y + 6, x + w + 6, y + h + 6], fill=(40, 50, 30))  # тінь
        d.rectangle([x, y, x + w, y + h], fill=c, outline=(30, 30, 30), width=2)
        d.line([x, y + h // 2, x + w, y + h // 2], fill=tuple(max(0, v - 40) for v in c), width=2)

    # Дерева
    for _ in range(450):
        x, y = rng.integers(0, width), rng.integers(0, height)
        r = int(rng.integers(8, 22))
        g = int(rng.integers(70, 130))
        d.ellipse([x - r + 4, y - r + 4, x + r + 4, y + r + 4], fill=(30, 45, 25))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(30, g, 35))

    # Посадковий майданчик — добре впізнаваний об'єкт
    cx, cy = width // 2, height // 2
    d.ellipse([cx - 110, cy - 110, cx + 110, cy + 110], fill=(70, 70, 75), outline=(240, 200, 0), width=10)
    d.rectangle([cx - 50, cy - 70, cx - 25, cy + 70], fill=(240, 240, 240))
    d.rectangle([cx + 25, cy - 70, cx + 50, cy + 70], fill=(240, 240, 240))
    d.rectangle([cx - 25, cy - 12, cx + 25, cy + 12], fill=(240, 240, 240))
    return img


def static_frame(size=(960, 720), seed=7) -> np.ndarray:
    """Один кадр (з посадковим майданчиком у центрі)."""
    m = make_map(seed=seed)
    cx, cy = m.width // 2, m.height // 2
    w, h = size
    return np.asarray(m.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)))


def flight_frames(n_frames=36, size=(640, 480), seed=7):
    """Камера летить по дузі над картою; повертає список кадрів (numpy)."""
    m = make_map(seed=seed)
    w, h = size
    frames = []
    for k in range(n_frames):
        t = k / max(1, n_frames - 1)
        cx = int(w / 2 + 50 + t * (m.width - w - 100))
        cy = int(m.height / 2 + 250 * np.sin(t * np.pi * 1.2))
        cy = min(max(cy, h // 2), m.height - h // 2)
        frames.append(np.asarray(m.crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2))))
    return frames
