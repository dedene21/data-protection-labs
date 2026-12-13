"""Linear Feedback Shift Register (LFSR) — генератор псевдовипадкових чисел.

У статті (Mardiyanto et al., ISITIA 2021) LFSR ініціалізується значенням seed,
яке і є ключем шифру. З послідовності станів LFSR будується таблиця перестановок
блоків зображення.

Тут реалізовано LFSR у формі Галуа (зсув вправо). Для кожної розрядності
обрано примітивний поліном, тому період максимальний: 2^n - 1.
"""

# Маски зворотного зв'язку (форма Галуа) для примітивних поліномів.
#   8 біт : x^8  + x^6  + x^5  + x^4 + 1
#  16 біт : x^16 + x^14 + x^13 + x^11 + 1   (класичний варіант, seed 44257 < 2^16)
#  24 біт : x^24 + x^23 + x^22 + x^17 + 1
#  32 біт : x^32 + x^22 + x^2  + x + 1
TAPS = {
    8: 0xB8,
    16: 0xB400,
    24: 0xE10000,
    32: 0x80200003,
}


class LFSR:
    def __init__(self, seed: int, bits: int = 16):
        if bits not in TAPS:
            raise ValueError(f"Підтримувані розрядності: {sorted(TAPS)}")
        self.bits = bits
        self.mask = (1 << bits) - 1
        self.taps = TAPS[bits]
        self.state = seed & self.mask
        if self.state == 0:
            # Нульовий стан LFSR — нерухома точка, генератор видаватиме самі нулі.
            raise ValueError("seed не може бути 0 (за модулем 2^bits)")

    def step(self) -> int:
        """Один такт регістра; повертає новий стан."""
        lsb = self.state & 1
        self.state >>= 1
        if lsb:
            self.state ^= self.taps
        return self.state

    def __iter__(self):
        return self

    def __next__(self) -> int:
        return self.step()


def permutation_table(seed: int, n: int, bits: int = 16) -> list[int]:
    """Таблиця перестановок як у статті: table[i] = (i-й стан LFSR) mod n.

    Блок i міняється місцями з блоком table[i] (див. рис. 6 статті:
    «Col*Row <-> table[col*row]»).
    """
    lfsr = LFSR(seed, bits)
    return [lfsr.step() % n for _ in range(n)]
