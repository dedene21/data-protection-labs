// Лабораторна 6. Error correction #1 — Hamming Code (Codewars).
// Спрощений код Гемінга з потроєнням бітів (bit length 3): кожен біт
// передається тричі, а при прийомі відновлюється голосуванням більшістю.
//
// Клас CodeWars — саме той код, що прийнятий на Codewars (усі тести пройдено).

using System;
using System.Text;

public class CodeWars
{
    // Кодування: символ -> ASCII -> 8-бітний двійковий -> кожен біт потроюється.
    // "hey" -> 01101000... -> 000111111000... (кожен біт тричі).
    public static string Encode(string text)
    {
        var sb = new StringBuilder();
        foreach (char c in text)
        {
            string bin = Convert.ToString((int)c, 2).PadLeft(8, '0');
            foreach (char b in bin)
            {
                sb.Append(b);
                sb.Append(b);
                sb.Append(b);
            }
        }
        return sb.ToString();
    }

    // Декодування: групи по 3 біти -> голосування більшістю (виправляє 1 перевернутий
    // біт у трійці) -> групи по 8 біт -> символ ASCII.
    public static string Decode(string bits)
    {
        var corrected = new StringBuilder();
        for (int i = 0; i < bits.Length; i += 3)
        {
            int ones = (bits[i] - '0') + (bits[i + 1] - '0') + (bits[i + 2] - '0');
            corrected.Append(ones >= 2 ? '1' : '0');
        }

        string cb = corrected.ToString();
        var sb = new StringBuilder();
        for (int i = 0; i < cb.Length; i += 8)
        {
            sb.Append((char)Convert.ToInt32(cb.Substring(i, 8), 2));
        }
        return sb.ToString();
    }

    public static void Main()
    {
        string enc = Encode("hey");
        Console.WriteLine(enc);
        // Імітуємо завади: перевертаємо кілька бітів — повідомлення все одно читається.
        char[] noisy = enc.ToCharArray();
        noisy[0] = noisy[0] == '0' ? '1' : '0';   // 000 -> 100
        noisy[5] = noisy[5] == '0' ? '1' : '0';
        Console.WriteLine(Decode(new string(noisy)));   // "hey"
    }
}
