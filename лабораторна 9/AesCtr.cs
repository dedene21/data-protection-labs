// Лабораторна 9. AES у режимі CTR (Counter) — зашифрування і розшифрування.
//
// У .NET перелік CipherMode не має режиму CTR (є CBC, ECB, CFB, CTS, OFB*),
// тому режим реалізовано вручну: AES використовується лише як блочний
// примітив E_K (Mode = ECB, Padding = None), а логіку лічильника та XOR
// написано власноруч.
//
//   Keystream_i = E_K(Counter_i),  Counter_{i+1} = Counter_i + 1 (mod 2^128)
//   C_i = P_i XOR Keystream_i          (зашифрування)
//   P_i = C_i XOR Keystream_i          (розшифрування — та сама операція)
//
// Властивості CTR:
//   * доповнення (padding) не потрібне — останній неповний блок просто
//     XOR-ується з частиною keystream, довжина шифротексту = довжина тексту;
//   * блоки незалежні: шифрування і розшифрування можна розпаралелити
//     та отримати довільний доступ до будь-якого блоку;
//   * для розшифрування потрібна лише функція E_K (D_K не використовується);
//   * пара (ключ, nonce/початковий лічильник) НІКОЛИ не повинна повторюватися.
//
// Код сумісний з C# 5 (.NET Framework csc.exe) і з .NET 6/8+.

using System;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

public static class AesCtr
{
    public const int BlockSize = 16;

    /// <summary>
    /// Основне перетворення CTR. Шифрування і розшифрування — одна й та сама функція.
    /// </summary>
    /// <param name="input">відкритий текст або шифротекст довільної довжини</param>
    /// <param name="key">ключ AES: 16, 24 або 32 байти</param>
    /// <param name="initialCounter">початковий блок лічильника (16 байт: nonce || counter)</param>
    public static byte[] Transform(byte[] input, byte[] key, byte[] initialCounter)
    {
        if (input == null) throw new ArgumentNullException("input");
        if (key == null) throw new ArgumentNullException("key");
        if (initialCounter == null || initialCounter.Length != BlockSize)
            throw new ArgumentException("Лічильник має бути 16 байт.", "initialCounter");

        byte[] output = new byte[input.Length];
        byte[] counter = (byte[])initialCounter.Clone();
        byte[] keystream = new byte[BlockSize];

        using (Aes aes = Aes.Create())
        {
            aes.Mode = CipherMode.ECB;        // лише "сирий" блочний шифр E_K
            aes.Padding = PaddingMode.None;
            aes.Key = key;

            using (ICryptoTransform encryptor = aes.CreateEncryptor())
            {
                for (int offset = 0; offset < input.Length; offset += BlockSize)
                {
                    // keystream = E_K(counter)
                    encryptor.TransformBlock(counter, 0, BlockSize, keystream, 0);

                    int n = Math.Min(BlockSize, input.Length - offset);
                    for (int i = 0; i < n; i++)
                        output[offset + i] = (byte)(input[offset + i] ^ keystream[i]);

                    IncrementCounter(counter);
                }
            }
        }
        return output;
    }

    /// <summary>Збільшує 128-бітний лічильник (big-endian) на 1 з переносом.</summary>
    public static void IncrementCounter(byte[] counter)
    {
        for (int i = counter.Length - 1; i >= 0; i--)
        {
            if (++counter[i] != 0) break;   // немає переносу — готово
        }
    }

    // Зручні обгортки у стилі прикладу з CBC: рядок -> байти -> рядок.
    public static byte[] Encrypt(string plainText, byte[] key, byte[] iv)
    {
        return Transform(Encoding.UTF8.GetBytes(plainText), key, iv);
    }

    public static string Decrypt(byte[] cipherText, byte[] key, byte[] iv)
    {
        return Encoding.UTF8.GetString(Transform(cipherText, key, iv));
    }

    /// <summary>
    /// Шифрування з випадковим лічильником: результат = IV (16 байт) || шифротекст.
    /// </summary>
    public static byte[] EncryptWithRandomIv(byte[] plain, byte[] key)
    {
        byte[] iv = RandomBytes(BlockSize);
        byte[] cipher = Transform(plain, key, iv);
        return iv.Concat(cipher).ToArray();
    }

    public static byte[] DecryptWithIv(byte[] ivAndCipher, byte[] key)
    {
        if (ivAndCipher.Length < BlockSize) throw new ArgumentException("Замалий шифротекст.");
        byte[] iv = ivAndCipher.Take(BlockSize).ToArray();
        byte[] cipher = ivAndCipher.Skip(BlockSize).ToArray();
        return Transform(cipher, key, iv);
    }

    public static byte[] RandomBytes(int n)
    {
        byte[] b = new byte[n];
        using (RandomNumberGenerator rng = RandomNumberGenerator.Create()) rng.GetBytes(b);
        return b;
    }
}

public static class Program
{
    static int failures = 0;

    public static int Main()
    {
        Console.OutputEncoding = Encoding.UTF8;

        Console.WriteLine("=== 1. Тестові вектори NIST SP 800-38A (F.5.1, F.5.5) ===");
        NistTests();

        Console.WriteLine();
        Console.WriteLine("=== 2. Демонстрація: зашифрування / розшифрування рядка ===");
        DemoString();

        Console.WriteLine();
        Console.WriteLine("=== 3. Довжини, не кратні 16 байтам (без padding) ===");
        RoundTripLengths();

        Console.WriteLine();
        Console.WriteLine("=== 4. ECB проти CTR: однакові блоки відкритого тексту ===");
        EcbVsCtr();

        Console.WriteLine();
        Console.WriteLine("=== 5. Небезпека повторного використання лічильника ===");
        NonceReuse();

        Console.WriteLine();
        Console.WriteLine(failures == 0 ? "УСІ ПЕРЕВІРКИ ПРОЙДЕНО" : ("ПОМИЛОК: " + failures));
        return failures == 0 ? 0 : 1;
    }

    static void NistTests()
    {
        string counter = "f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff";
        string plain = "6bc1bee22e409f96e93d7e117393172a" + "ae2d8a571e03ac9c9eb76fac45af8e51"
                     + "30c81c46a35ce411e5fbc1191a0a52ef" + "f69f2445df4f9b17ad2b417be66c3710";

        // F.5.1 CTR-AES128.Encrypt
        CheckVector("AES-128", "2b7e151628aed2a6abf7158809cf4f3c", counter, plain,
            "874d6191b620e3261bef6864990db6ce" + "9806f66b7970fdff8617187bb9fffdff"
          + "5ae4df3edbd5d35e5b4f09020db03eab" + "1e031dda2fbe03d1792170a0f3009cee");

        // F.5.5 CTR-AES256.Encrypt
        CheckVector("AES-256", "603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4", counter, plain,
            "601ec313775789a5b7a7f504bbf3d228" + "f443e3ca4d62b59aca84e990cacaf5c5"
          + "2b0930daa23de94ce87017ba2d84988d" + "dfc9c58db67aada613c2dd08457941a6");
    }

    static void CheckVector(string name, string keyHex, string ctrHex, string plainHex, string expectedHex)
    {
        byte[] key = FromHex(keyHex), ctr = FromHex(ctrHex), plain = FromHex(plainHex);
        byte[] cipher = AesCtr.Transform(plain, key, ctr);
        byte[] back = AesCtr.Transform(cipher, key, ctr);

        Check(name + " зашифрування збігається з NIST", ToHex(cipher) == expectedHex);
        Check(name + " розшифрування повертає відкритий текст", ToHex(back) == plainHex);
    }

    static void DemoString()
    {
        byte[] key = AesCtr.RandomBytes(32);  // AES-256
        byte[] iv = AesCtr.RandomBytes(16);
        string text = "Захист даних, ДК-61мн: AES у режимі CTR!";

        byte[] cipher = AesCtr.Encrypt(text, key, iv);
        string decrypted = AesCtr.Decrypt(cipher, key, iv);

        Console.WriteLine("Ключ:        " + ToHex(key));
        Console.WriteLine("Лічильник:   " + ToHex(iv));
        Console.WriteLine("Текст:       " + text);
        Console.WriteLine("Шифротекст:  " + Convert.ToBase64String(cipher));
        Console.WriteLine("Розшифровано:" + " " + decrypted);
        Check("рядок відновлено", decrypted == text);
        Check("довжина шифротексту = довжині тексту в байтах",
              cipher.Length == Encoding.UTF8.GetByteCount(text));

        // Неправильний ключ дає "сміття"
        byte[] wrongKey = (byte[])key.Clone();
        wrongKey[0] ^= 1;
        Check("з неправильним ключем текст не відновлюється",
              AesCtr.Decrypt(cipher, wrongKey, iv) != text);
    }

    static void RoundTripLengths()
    {
        byte[] key = AesCtr.RandomBytes(16);
        bool ok = true;
        foreach (int len in new[] { 0, 1, 15, 16, 17, 31, 32, 33, 100, 1000 })
        {
            byte[] data = AesCtr.RandomBytes(len);
            byte[] packed = AesCtr.EncryptWithRandomIv(data, key);
            byte[] back = AesCtr.DecryptWithIv(packed, key);
            bool same = back.SequenceEqual(data) && packed.Length == len + 16;
            Console.WriteLine("  довжина " + len.ToString().PadLeft(4) + " байт -> " + (same ? "OK" : "FAIL"));
            ok &= same;
        }
        Check("round-trip для всіх довжин", ok);
    }

    static void EcbVsCtr()
    {
        byte[] key = AesCtr.RandomBytes(16);
        byte[] iv = AesCtr.RandomBytes(16);
        // три однакові блоки по 16 байт
        byte[] plain = Encoding.ASCII.GetBytes("SAME_BLOCK_16B!!SAME_BLOCK_16B!!SAME_BLOCK_16B!!");

        byte[] ecb;
        using (Aes aes = Aes.Create())
        {
            aes.Mode = CipherMode.ECB;
            aes.Padding = PaddingMode.None;
            aes.Key = key;
            using (ICryptoTransform e = aes.CreateEncryptor())
                ecb = e.TransformFinalBlock(plain, 0, plain.Length);
        }
        byte[] ctr = AesCtr.Transform(plain, key, iv);

        Console.WriteLine("  ECB:");
        PrintBlocks(ecb);
        Console.WriteLine("  CTR:");
        PrintBlocks(ctr);

        Check("ECB: однакові блоки -> однаковий шифротекст (видно паттерн)",
              Block(ecb, 0) == Block(ecb, 1) && Block(ecb, 1) == Block(ecb, 2));
        Check("CTR: однакові блоки -> різний шифротекст",
              Block(ctr, 0) != Block(ctr, 1) && Block(ctr, 1) != Block(ctr, 2));
    }

    static void NonceReuse()
    {
        // Якщо два повідомлення зашифровано тим самим (ключ, лічильник),
        // то C1 xor C2 = P1 xor P2 — keystream скорочується, і знаючи P1, легко знайти P2.
        byte[] key = AesCtr.RandomBytes(16);
        byte[] iv = AesCtr.RandomBytes(16);
        byte[] p1 = Encoding.ASCII.GetBytes("Attack at dawn! Bring 10 people.");
        byte[] p2 = Encoding.ASCII.GetBytes("Retreat at once, the plan leaked");
        byte[] c1 = AesCtr.Transform(p1, key, iv);
        byte[] c2 = AesCtr.Transform(p2, key, iv);

        byte[] recovered = new byte[p2.Length];
        for (int i = 0; i < recovered.Length; i++)
            recovered[i] = (byte)(c1[i] ^ c2[i] ^ p1[i]);   // без знання ключа!

        Console.WriteLine("  Нападник знає P1 і бачить C1, C2. Відновлене P2: " + Encoding.ASCII.GetString(recovered));
        Check("при повторі лічильника P2 відновлюється без ключа (тому IV має бути унікальним)",
              recovered.SequenceEqual(p2));
    }

    // ---------- допоміжні функції ----------

    static void Check(string what, bool ok)
    {
        Console.WriteLine("  [" + (ok ? "OK" : "FAIL") + "] " + what);
        if (!ok) failures++;
    }

    static string Block(byte[] data, int index)
    {
        return ToHex(data.Skip(index * 16).Take(16).ToArray());
    }

    static void PrintBlocks(byte[] data)
    {
        for (int i = 0; i * 16 < data.Length; i++)
            Console.WriteLine("    блок " + i + ": " + Block(data, i));
    }

    static string ToHex(byte[] data)
    {
        return BitConverter.ToString(data).Replace("-", "").ToLowerInvariant();
    }

    static byte[] FromHex(string hex)
    {
        byte[] r = new byte[hex.Length / 2];
        for (int i = 0; i < r.Length; i++)
            r[i] = Convert.ToByte(hex.Substring(2 * i, 2), 16);
        return r;
    }
}
