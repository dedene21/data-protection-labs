"""Лабораторна робота 1 — шифрування відеокадрів перемішуванням блоків (LFSR).

Відтворення алгоритму зі статті:
  R. Mardiyanto et al., "Low Cost Analog Video Transmission Security of
  Unmanned Aerial Vehicle (UAV) based on Linear Feedback Shift Register (LFSR)",
  ISITIA 2021, doi:10.1109/ISITIA52817.2021.9502241.

Приклади:
  python main.py demo
  python main.py encrypt photo.jpg enc.png --seed 44257 --cols 16 --rows 12
  python main.py decrypt enc.png dec.png --seed 44257 --cols 16 --rows 12
  python main.py video                      # згенерований "політ" БПЛА
  python main.py video --input frames_dir/  # власні кадри (папка або .gif)
"""

import argparse
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageSequence

import testscene
from metrics import correlation, similarity
from scrambler import FrameCipher, crop_to_grid, decrypt, encrypt

OUT = Path(__file__).parent / "output"


def load(path) -> np.ndarray:
    return np.asarray(Image.open(path).convert("RGB"))


def save(arr: np.ndarray, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(path)


def analog_channel(img: np.ndarray, sigma: float, rng) -> np.ndarray:
    """Груба модель аналогового каналу PAL: легке розмиття + гаусів шум."""
    if sigma <= 0:
        return img
    blurred = img.astype(np.float64)
    blurred = (blurred + np.roll(blurred, 1, axis=1)) / 2  # обмежена смуга по горизонталі
    noisy = blurred + rng.normal(0, sigma, img.shape)
    return noisy.clip(0, 255).astype(np.uint8)


# ---------------------------------------------------------------- commands

def cmd_encrypt(a):
    img = load(a.input)
    out = encrypt(img, a.seed, a.cols, a.rows, a.bits)
    save(out, Path(a.output))
    print(f"Зашифровано -> {a.output}  (схожість з оригіналом {similarity(crop_to_grid(img, a.cols, a.rows), out):.2f}%)")


def cmd_decrypt(a):
    img = load(a.input)
    save(decrypt(img, a.seed, a.cols, a.rows, a.bits), Path(a.output))
    print(f"Розшифровано -> {a.output}")


def cmd_demo(a):
    """Експеримент «Encryption Using Static Image» (табл. I-III статті)."""
    out = OUT / "demo"
    img = load(a.image) if a.image else testscene.static_frame()
    img = crop_to_grid(img, a.cols, a.rows)
    save(img, out / "original.png")
    rng = np.random.default_rng(0)

    print(f"Зображення {img.shape[1]}x{img.shape[0]}, сітка {a.cols}x{a.rows} = {a.cols * a.rows} блоків, LFSR {a.bits} біт")
    print(f"Модель каналу: шум sigma={a.noise}\n")
    header = f"{'Seed':>8} | {'r (orig/enc)':>13} | {'Similarity enc %':>16} | {'Similarity dec %':>16} | {'Без каналу':>10}"
    print(header)
    print("-" * len(header))
    rows_md = []
    enc_sims, dec_sims = [], []
    for seed in a.seeds:
        enc = encrypt(img, seed, a.cols, a.rows, a.bits)
        received = analog_channel(enc, a.noise, rng)
        dec = decrypt(received, seed, a.cols, a.rows, a.bits)
        exact = np.array_equal(decrypt(enc, seed, a.cols, a.rows, a.bits), img)
        r = correlation(img, enc)
        s_enc, s_dec = abs(r) * 100, similarity(img, dec)
        enc_sims.append(s_enc)
        dec_sims.append(s_dec)
        save(enc, out / f"encrypted_{seed}.png")
        save(received, out / f"received_{seed}.png")
        save(dec, out / f"decrypted_{seed}.png")
        print(f"{seed:>8} | {r:>13.6f} | {s_enc:>16.2f} | {s_dec:>16.2f} | {'100% ✔' if exact else 'ПОМИЛКА':>10}")
        rows_md.append(f"| {seed} | {r:.6f} | {s_enc:.2f} | {s_dec:.2f} |")
    print("-" * len(header))
    print(f"{'Середнє':>8} | {'':>13} | {np.mean(enc_sims):>16.2f} | {np.mean(dec_sims):>16.2f} |")

    # Час обробки одного кадру
    cipher = FrameCipher(a.seeds[0], a.cols, a.rows, a.bits)
    t0 = time.perf_counter()
    for _ in range(50):
        cipher.decrypt(cipher.encrypt(img))
    dt = (time.perf_counter() - t0) / 50 * 1000
    print(f"\nШифрування+розшифрування одного кадру: {dt:.2f} мс")

    md = ["| Seed | Correlation coefficient | Similarity enc (%) | Similarity dec (%) |",
          "|---|---|---|---|", *rows_md,
          f"| **Average** | | **{np.mean(enc_sims):.2f}** | **{np.mean(dec_sims):.2f}** |"]
    (out / "results.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Результати збережено в {out}")


def _label(img: np.ndarray, text: str) -> np.ndarray:
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 8 * len(text) + 10, 20], fill=(0, 0, 0))
    d.text((5, 4), text, fill=(255, 255, 0))
    return np.asarray(im)


def _read_frames(src: str):
    p = Path(src)
    if p.is_dir():
        files = sorted(f for f in p.iterdir() if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp"})
        return [load(f) for f in files]
    return [np.asarray(f.convert("RGB")) for f in ImageSequence.Iterator(Image.open(p))]


def cmd_video(a):
    """Шифрування серії кадрів: видно, як змінюються зашифровані кадри."""
    out = OUT / "video"
    frames = _read_frames(a.input) if a.input else testscene.flight_frames(a.frames)
    cipher = FrameCipher(a.seed, a.cols, a.rows, a.bits)
    rng = np.random.default_rng(1)

    enc_frames, combo, sims = [], [], []
    t0 = time.perf_counter()
    for f in frames:
        f = crop_to_grid(f, a.cols, a.rows)
        e = cipher.encrypt(f)
        d = cipher.decrypt(analog_channel(e, a.noise, rng))
        sims.append((similarity(f, e), similarity(f, d)))
        enc_frames.append(e)
        combo.append(np.hstack([_label(f, "original (camera)"),
                                _label(e, f"encrypted, seed={a.seed}"),
                                _label(d, "decrypted (ground)")]))
    dt = (time.perf_counter() - t0) / len(frames) * 1000

    out.mkdir(parents=True, exist_ok=True)
    gif = lambda arrs, name: [Image.fromarray(x) for x in arrs][0].save(
        out / name, save_all=True, append_images=[Image.fromarray(x) for x in arrs[1:]],
        duration=1000 // a.fps, loop=0)
    gif(enc_frames, "encrypted.gif")
    gif(combo, "side_by_side.gif")
    for k in (0, len(frames) // 2, len(frames) - 1):
        save(combo[k], out / f"frame_{k:03d}.png")

    s = np.array(sims)
    print(f"Кадрів: {len(frames)}, сітка {a.cols}x{a.rows}, seed={a.seed}")
    print(f"Середня схожість оригінал/зашифрований:  {s[:, 0].mean():.2f}%")
    print(f"Середня схожість оригінал/розшифрований: {s[:, 1].mean():.2f}%")
    print(f"Обробка одного кадру: {dt:.2f} мс")
    print(f"Анімації: {out / 'side_by_side.gif'}, {out / 'encrypted.gif'}")


def main():
    p = argparse.ArgumentParser(description="LFSR block-scrambling cipher (ISITIA 2021)")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp, seed=True):
        if seed:
            sp.add_argument("--seed", type=int, default=44257, help="ключ (початковий стан LFSR)")
        sp.add_argument("--cols", type=int, default=16, help="кількість блоків по горизонталі")
        sp.add_argument("--rows", type=int, default=12, help="кількість блоків по вертикалі")
        sp.add_argument("--bits", type=int, default=16, choices=[8, 16, 24, 32], help="розрядність LFSR")

    s = sub.add_parser("encrypt", help="зашифрувати зображення")
    s.add_argument("input"); s.add_argument("output"); common(s)
    s.set_defaults(func=cmd_encrypt)

    s = sub.add_parser("decrypt", help="розшифрувати зображення")
    s.add_argument("input"); s.add_argument("output"); common(s)
    s.set_defaults(func=cmd_decrypt)

    s = sub.add_parser("demo", help="експеримент зі статичним кадром і кількома ключами")
    s.add_argument("--image", help="власне зображення (інакше — згенерований аерознімок)")
    s.add_argument("--seeds", type=int, nargs="+", default=[44257, 1234, 1111])
    s.add_argument("--noise", type=float, default=6.0, help="шум аналогового каналу (0 — без шуму)")
    common(s, seed=False)
    s.set_defaults(func=cmd_demo)

    s = sub.add_parser("video", help="шифрування серії кадрів -> GIF")
    s.add_argument("--input", help="папка з кадрами або .gif (інакше — згенерований політ)")
    s.add_argument("--frames", type=int, default=36)
    s.add_argument("--fps", type=int, default=8)
    s.add_argument("--noise", type=float, default=6.0)
    common(s)
    s.set_defaults(func=cmd_video)

    a = p.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
