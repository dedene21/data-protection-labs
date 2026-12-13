"""Бенчмарк атаки повного перебору (brute force) для цифрових паролів + MD5.

Мета лабораторної: побачити, з якої довжини пароля перебір втрачає сенс.
Скрипт заміряє реальну швидкість хешування MD5 на цій машині (найгірший випадок —
PIN не знайдено до останньої комбінації) і екстраполює час перебору на паролі
різної довжини.
"""

import hashlib
import time


def crack_pin(target_hash: str, digits: int = 5) -> str | None:
    """Повний перебір усіх цифрових комбінацій заданої довжини."""
    for i in range(10 ** digits):
        pin = str(i).zfill(digits)
        if hashlib.md5(pin.encode()).hexdigest() == target_hash:
            return pin
    return None


def human_time(seconds: float) -> str:
    units = [("с", 1), ("хв", 60), ("год", 3600), ("дні", 86400), ("роки", 86400 * 365)]
    for name, size in reversed(units):
        if seconds >= size or name == "с":
            return f"{seconds / size:,.1f} {name}"
    return f"{seconds:.1f} с"


def main():
    # Найгірший випадок: шукаємо найбільший 5-значний PIN -> перебираємо всі 100 000.
    target = hashlib.md5("99999".encode()).hexdigest()
    t0 = time.perf_counter()
    found = crack_pin(target, 5)
    dt = time.perf_counter() - t0
    rate = 100_000 / dt

    print(f"Знайдено PIN: {found}")
    print(f"Повний перебір 5-значного PIN (100 000 варіантів): {dt:.3f} с")
    print(f"Швидкість MD5 (чистий Python): {rate:,.0f} хешів/с\n")

    print(f"{'Довжина':>8} | {'Варіантів (10^L)':>18} | {'Час перебору':>18}")
    print("-" * 52)
    for L in range(4, 17):
        secs = 10 ** L / rate
        print(f"{L:>8} | {10 ** L:>18,} | {human_time(secs):>18}")

    print("\nПримітка: спеціалізований GPU рахує MD5 на кілька порядків швидше")
    print("(мільярди хешів/с), тому реальні межі зсуваються, але висновок той самий:")
    print("довжина пароля має зростати, а MD5 для паролів давно не рекомендують")
    print("(використовують bcrypt / scrypt / Argon2 із сіллю).")


if __name__ == "__main__":
    main()
