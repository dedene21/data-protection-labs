"""CodinGame: Hacking at RobberCity (Medium).

Аліса й Боб реалізують «протокол двох замків» на XOR з одноразовими ключами:
    m1 = M ^ A          (Аліса -> Боб)
    m2 = M ^ A ^ B      (Боб -> Аліса)
    m3 = M ^ B          (Аліса -> Боб, після зняття свого ключа)

Перехопивши всі три повідомлення, атакувальник отримує:
    m1 ^ m2 ^ m3 = (M^A) ^ (M^A^B) ^ (M^B) = M
бо X ^ X = 0. Ключі A і B взагалі не потрібні.

Окремо кожне повідомлення — це one-time pad, який не зламати.
Але по одному й тому самому каналу пройшли три шифротексти, пов'язані між собою
(ключі використані повторно), тому ламається не алгоритм, а протокол.
"""


def crack(m1: str, m2: str, m3: str) -> str:
    a, b, c = (bytes.fromhex(x) for x in (m1, m2, m3))
    return bytes(x ^ y ^ z for x, y, z in zip(a, b, c)).decode("ascii")


if __name__ == "__main__":
    print(crack(input().strip(), input().strip(), input().strip()))
