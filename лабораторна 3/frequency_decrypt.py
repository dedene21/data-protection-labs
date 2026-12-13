"""CodinGame: Frequency-Based Decryption (Medium).

Шифр зсуву (Цезаря) ламається без ключа частотним аналізом:
перебираємо всі 26 зсувів, для кожного рахуємо розподіл літер «розшифрованого»
тексту і порівнюємо його з частотами англійської мови критерієм хі-квадрат.
Правильний зсув дає найменшу розбіжність.

Зсув застосовується лише до літер; регістр зберігається, інші символи — без змін.
"""

import string

# Частоти англійських літер з умови задачі, %
ENGLISH = {
    "A": 8.08, "B": 1.67, "C": 3.18, "D": 3.99, "E": 12.56, "F": 2.17, "G": 1.80,
    "H": 5.27, "I": 7.24, "J": 0.14, "K": 0.63, "L": 4.04, "M": 2.60, "N": 7.38,
    "O": 7.47, "P": 1.91, "Q": 0.09, "R": 6.42, "S": 6.59, "T": 9.15, "U": 2.79,
    "V": 1.00, "W": 1.89, "X": 0.21, "Y": 1.65, "Z": 0.07,
}
EXPECTED = [ENGLISH[c] / 100 for c in string.ascii_uppercase]


def shift_text(text: str, k: int) -> str:
    """Зсуває кожну літеру на k позицій (зі збереженням регістру)."""
    out = []
    for ch in text:
        if "a" <= ch <= "z":
            out.append(chr((ord(ch) - 97 + k) % 26 + 97))
        elif "A" <= ch <= "Z":
            out.append(chr((ord(ch) - 65 + k) % 26 + 65))
        else:
            out.append(ch)
    return "".join(out)


def letter_counts(text: str) -> list[int]:
    counts = [0] * 26
    for ch in text.upper():
        if "A" <= ch <= "Z":
            counts[ord(ch) - 65] += 1
    return counts


def chi_squared(counts: list[int], shift: int) -> float:
    """Розбіжність, якщо текст зашифровано зсувом `shift`.

    Літера відкритого тексту p перетворилася на (p + shift), тому
    спостережувана кількість для p — це counts[(p + shift) % 26].
    """
    total = sum(counts)
    return sum(
        (counts[(p + shift) % 26] - total * EXPECTED[p]) ** 2 / (total * EXPECTED[p])
        for p in range(26)
    )


def find_shift(cipher: str) -> int:
    counts = letter_counts(cipher)
    if sum(counts) == 0:
        return 0
    return min(range(26), key=lambda s: chi_squared(counts, s))


def decrypt(cipher: str) -> str:
    return shift_text(cipher, -find_shift(cipher))


if __name__ == "__main__":
    import sys
    print(decrypt(sys.stdin.read().rstrip("\n")))
