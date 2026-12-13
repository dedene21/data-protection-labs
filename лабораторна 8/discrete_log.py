"""CodinGame: Discrete Log Problem (Hard).

Дано відкритий ключ ElGamal (G, H, Q). Знайти найменший X: G^X mod Q = H.

Повний перебір X = 0, 1, 2, ... має складність O(Q) і проходить лише перші тести.
Тут використано алгоритм Baby-step Giant-step (Шенкса) — «зустріч посередині»,
складність O(sqrt(Q)) за часом і пам'яттю.

Ідея: шукаємо X у вигляді X = i*n + j, де n = ceil(sqrt(Q)), 0 <= j < n.
    G^(i*n + j) = H  (mod Q)
    G^j = H * (G^(-n))^i  (mod Q)
«Малі кроки»: таблиця {G^j : j} для j = 0..n-1.
«Великі кроки»: перебираємо i = 0, 1, ... і шукаємо H*(G^-n)^i у таблиці.
"""

import math
import sys


def discrete_log(g: int, h: int, q: int) -> int | None:
    g %= q
    h %= q
    n = int(math.isqrt(q)) + 1

    # Малі кроки: зберігаємо НАЙМЕНШИЙ j для кожного значення G^j.
    baby = {}
    cur = 1
    for j in range(n):
        baby.setdefault(cur, j)
        cur = cur * g % q

    # Множник для великих кроків: (G^n)^(-1) mod Q (обернений елемент існує, бо Q просте).
    factor = pow(g, -n, q)

    gamma = h
    for i in range(n + 1):
        if gamma in baby:
            return i * n + baby[gamma]        # перший збіг при зростанні i -> найменший X
        gamma = gamma * factor % q
    return None


def main():
    g, h, q = (int(i) for i in input().split())
    print(discrete_log(g, h, q))


if __name__ == "__main__":
    main()
