# Лабораторна робота №2. Encryption/Decryption of Enigma Machine

Задача з CodinGame: [Encryption/Decryption of Enigma Machine](https://www.codingame.com/training/easy/encryptiondecryption-of-enigma-machine)
(Easy). Розв'язок прийнято з результатом **100 %** (6/6 тестів).

## Алгоритм

Модель поєднує два базові криптографічні примітиви:

1. **Зсув (шифр Цезаря зі змінним ключем).** i-та літера зсувається на `N + i`,
   де `N` — початкове число: `AAA` при `N = 4` → `EFG`.
2. **Заміна через три ротори.** Кожен ротор — таблиця підстановки алфавіту
   `A..Z`; повідомлення послідовно проходить ротори I → II → III.

**Розшифрування** — обернені операції у зворотному порядку: обернені
підстановки роторів III → II → I, потім зсув на `−(N + i)`.

## Запуск

```bash
printf 'ENCODE\n4\nBDFHJLCPRTXVZNYEIWGAKMUSQO\nAJDKSIRUXBLHWTMCQGZNPYFVOE\nEKMFLGDQVZNTOWYHXUSPAIBRCJ\nAAA\n' | python enigma.py
# KQF
```

Формат вводу: операція (`ENCODE`/`DECODE`), початковий зсув, три ротори, повідомлення.
