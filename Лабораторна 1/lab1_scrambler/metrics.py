"""Метрика схожості зі статті: коефіцієнт кореляції Пірсона між зображеннями.

У таблицях I-III статті «Similarity (%)» = |r| * 100.
"""

import numpy as np


def to_gray(img: np.ndarray) -> np.ndarray:
    img = img.astype(np.float64)
    if img.ndim == 3:
        img = img[..., :3] @ np.array([0.299, 0.587, 0.114])
    return img


def correlation(a: np.ndarray, b: np.ndarray) -> float:
    ga, gb = to_gray(a), to_gray(b)
    h = min(ga.shape[0], gb.shape[0])
    w = min(ga.shape[1], gb.shape[1])
    return float(np.corrcoef(ga[:h, :w].ravel(), gb[:h, :w].ravel())[0, 1])


def similarity(a: np.ndarray, b: np.ndarray) -> float:
    return abs(correlation(a, b)) * 100.0
