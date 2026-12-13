# Лабораторна робота №9. AES у режимі CTR (Counter)

Реалізація зашифрування і розшифрування AES у режимі **CTR** на C#.

У .NET `CipherMode` немає режиму CTR, тому режим реалізовано вручну:
`System.Security.Cryptography.Aes` використовується лише як блочний примітив
`E_K` (`Mode = ECB`, `Padding = None`), а лічильник і XOR написано у коді.

```
Keystream_i = E_K(Counter_i),   Counter_{i+1} = Counter_i + 1  (mod 2^128, big-endian)
C_i = P_i XOR Keystream_i       — зашифрування
P_i = C_i XOR Keystream_i       — розшифрування (та сама функція)
```

## Основний API (`AesCtr`)

| Метод | Що робить |
|---|---|
| `Transform(input, key, counter)` | ядро CTR: шифрує і розшифровує |
| `Encrypt(string, key, iv)` / `Decrypt(byte[], key, iv)` | обгортки для рядків (UTF-8) |
| `EncryptWithRandomIv(data, key)` / `DecryptWithIv(data, key)` | формат `IV ‖ шифротекст` з випадковим IV |

Ключ: 16, 24 або 32 байти (AES-128/192/256). Лічильник: 16 байт.

## Що перевіряє `Main`

1. Тестові вектори **NIST SP 800-38A** F.5.1 (AES-128) і F.5.5 (AES-256), зокрема
   перенос у лічильнику `...feff → ...ff00`.
2. Шифрування й розшифрування рядка з кирилицею.
3. Довжини 0…1000 байт, не кратні 16: padding не потрібен, довжина шифротексту дорівнює довжині тексту.
4. ECB проти CTR: в ECB однакові блоки дають однаковий шифротекст, у CTR — різний.
5. Атака на повторний лічильник: `C1 ⊕ C2 = P1 ⊕ P2`, тож пару (ключ, IV) не можна використовувати повторно.

## Запуск

```bash
dotnet run                     # .NET 6/8+ SDK
```

або без SDK, компілятором .NET Framework (Windows):

```powershell
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /utf8output AesCtr.cs
.\AesCtr.exe
```
