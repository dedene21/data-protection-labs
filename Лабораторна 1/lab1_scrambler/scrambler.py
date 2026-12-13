"""Шифрування кадру перемішуванням блоків (block scrambling) на основі LFSR.

Алгоритм зі статті:
  1. За seed будується таблиця перестановок table (LFSR).
  2. Кадр ділиться на сітку cols x rows блоків (у статті 4x3 ... 16x12).
  3. Шифрування:   for i = 0..N-1:      swap(block[i], block[table[i]])
  4. Розшифрування: for i = N-1..0:     swap(block[i], block[table[i]])
     (той самий ключ, ті самі обміни, але у зворотному порядку).
"""

import numpy as np

from lfsr import permutation_table


def crop_to_grid(img: np.ndarray, cols: int, rows: int) -> np.ndarray:
    """Обрізає кадр так, щоб він ділився на сітку без залишку."""
    h, w = img.shape[:2]
    bh, bw = h // rows, w // cols
    if bh == 0 or bw == 0:
        raise ValueError("Сітка занадто дрібна для цього зображення")
    return img[: bh * rows, : bw * cols]


def split_blocks(img: np.ndarray, cols: int, rows: int) -> np.ndarray:
    """(H, W, C) -> (N, bh, bw, C), блоки нумеруються зліва направо, згори вниз."""
    h, w, c = img.shape
    bh, bw = h // rows, w // cols
    return (img.reshape(rows, bh, cols, bw, c)
               .swapaxes(1, 2)
               .reshape(rows * cols, bh, bw, c))


def join_blocks(blocks: np.ndarray, cols: int, rows: int) -> np.ndarray:
    """Обернене до split_blocks."""
    n, bh, bw, c = blocks.shape
    return (blocks.reshape(rows, cols, bh, bw, c)
                  .swapaxes(1, 2)
                  .reshape(rows * bh, cols * bw, c))


def encryption_order(seed: int, n: int, bits: int = 16) -> np.ndarray:
    """Виконує обміни шифрування над індексами блоків.

    Результат order: на позиції k зашифрованого кадру стоїть блок order[k]
    оригіналу. Обчислюється один раз на ключ і далі застосовується до кожного
    кадру відео (як і в статті — таблиця фіксована для всієї передачі).
    """
    table = permutation_table(seed, n, bits)
    order = list(range(n))
    for i in range(n):
        j = table[i]
        order[i], order[j] = order[j], order[i]
    return np.array(order)


def decryption_order(seed: int, n: int, bits: int = 16) -> np.ndarray:
    """Ті самі обміни, але у зворотному порядку (i = N-1 .. 0)."""
    table = permutation_table(seed, n, bits)
    order = list(range(n))
    for i in reversed(range(n)):
        j = table[i]
        order[i], order[j] = order[j], order[i]
    return np.array(order)


def _as3d(img: np.ndarray):
    if img.ndim == 2:
        return img[:, :, None], True
    return img, False


def _apply(img: np.ndarray, order: np.ndarray, cols: int, rows: int) -> np.ndarray:
    img, gray = _as3d(img)
    img = crop_to_grid(img, cols, rows)
    blocks = split_blocks(img, cols, rows)
    out = join_blocks(blocks[order], cols, rows)
    return out[:, :, 0] if gray else out


def encrypt(img: np.ndarray, seed: int, cols: int, rows: int, bits: int = 16) -> np.ndarray:
    return _apply(img, encryption_order(seed, cols * rows, bits), cols, rows)


def decrypt(img: np.ndarray, seed: int, cols: int, rows: int, bits: int = 16) -> np.ndarray:
    return _apply(img, decryption_order(seed, cols * rows, bits), cols, rows)


class FrameCipher:
    """Шифратор для послідовності кадрів: таблиця рахується один раз."""

    def __init__(self, seed: int, cols: int, rows: int, bits: int = 16):
        self.cols, self.rows = cols, rows
        n = cols * rows
        self.enc = encryption_order(seed, n, bits)
        self.dec = decryption_order(seed, n, bits)

    def encrypt(self, frame: np.ndarray) -> np.ndarray:
        return _apply(frame, self.enc, self.cols, self.rows)

    def decrypt(self, frame: np.ndarray) -> np.ndarray:
        return _apply(frame, self.dec, self.cols, self.rows)
