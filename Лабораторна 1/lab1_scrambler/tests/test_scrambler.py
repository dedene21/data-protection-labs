"""Тести. Запуск: python -m pytest tests  або  python tests/test_scrambler.py"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lfsr import LFSR, permutation_table  # noqa: E402
from scrambler import FrameCipher, decrypt, encrypt, encryption_order  # noqa: E402


def test_lfsr_max_period():
    for bits in (8, 16):
        r = LFSR(1, bits)
        start = r.state
        period = 1
        while r.step() != start:
            period += 1
        assert period == 2 ** bits - 1, (bits, period)


def test_table_deterministic_and_seed_dependent():
    assert permutation_table(44257, 192) == permutation_table(44257, 192)
    assert permutation_table(44257, 192) != permutation_table(1234, 192)


def test_order_is_permutation():
    o = encryption_order(44257, 192)
    assert sorted(o.tolist()) == list(range(192))


def test_roundtrip_rgb_and_gray():
    rng = np.random.default_rng(0)
    for shape in [(480, 640, 3), (360, 640), (123, 457, 3)]:
        img = rng.integers(0, 256, shape, dtype=np.uint8)
        for seed in (44257, 1234, 1111, 1):
            enc = encrypt(img, seed, 16, 12)
            dec = decrypt(enc, seed, 16, 12)
            h, w = enc.shape[:2]
            assert np.array_equal(dec, img[:h, :w])
            assert not np.array_equal(enc, img[:h, :w])


def test_wrong_key_fails():
    rng = np.random.default_rng(1)
    img = rng.integers(0, 256, (480, 640, 3), dtype=np.uint8)
    enc = encrypt(img, 44257, 16, 12)
    assert not np.array_equal(decrypt(enc, 44258, 16, 12), img)


def test_frame_cipher_matches_functions():
    rng = np.random.default_rng(2)
    img = rng.integers(0, 256, (240, 320, 3), dtype=np.uint8)
    c = FrameCipher(44257, 4, 3)
    assert np.array_equal(c.encrypt(img), encrypt(img, 44257, 4, 3))
    assert np.array_equal(c.decrypt(c.encrypt(img)), img)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("OK ", name)
