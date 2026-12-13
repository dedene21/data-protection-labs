"""CodinGame: Encryption/Decryption of Enigma Machine.

Вхід:
    рядок 1 — операція: ENCODE або DECODE
    рядок 2 — початковий зсув N (pseudo-random number)
    рядки 3-5 — три ротори (таблиці заміни алфавіту A..Z)
    рядок 6 — повідомлення (великі латинські літери)

ENCODE: зсув Цезаря зі збільшенням (i-та літера зсувається на N + i),
        потім заміна через ротори 1 -> 2 -> 3.
DECODE: обернені заміни через ротори 3 -> 2 -> 1, потім зсув на -(N + i).
"""

import string

ALPHA = string.ascii_uppercase


def shift(msg: str, n: int, sign: int) -> str:
    return "".join(ALPHA[(ALPHA.index(c) + sign * (n + i)) % 26] for i, c in enumerate(msg))


def encode(msg: str, n: int, rotors: list[str]) -> str:
    msg = shift(msg, n, +1)
    for r in rotors:
        msg = msg.translate(str.maketrans(ALPHA, r))
    return msg


def decode(msg: str, n: int, rotors: list[str]) -> str:
    for r in reversed(rotors):
        msg = msg.translate(str.maketrans(r, ALPHA))
    return shift(msg, n, -1)


def main():
    operation = input().strip()
    n = int(input())
    rotors = [input().strip() for _ in range(3)]
    message = input().strip()
    print(encode(message, n, rotors) if operation == "ENCODE" else decode(message, n, rotors))


if __name__ == "__main__":
    main()
