// Лабораторна 5. Crack the PIN (Codewars) — підбір 5-значного PIN за MD5-хешем
// методом повного перебору (brute force).
//
// Клас CodeWars.crack — саме той код, що прийнятий на Codewars (усі тести пройдено).
// Main демонструє роботу та заміряє час перебору.

using System;
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;

public class CodeWars
{
    // Повний перебір усіх комбінацій від "00000" до "99999".
    // Кожну хешуємо MD5 і порівнюємо з цільовим хешем.
    public static string crack(string hash)
    {
        using (MD5 md5 = MD5.Create())
        {
            for (int i = 0; i <= 99999; i++)
            {
                string pin = i.ToString("D5");                 // 5 цифр із провідними нулями
                byte[] bytes = md5.ComputeHash(Encoding.ASCII.GetBytes(pin));
                string h = BitConverter.ToString(bytes).Replace("-", "").ToLower();
                if (h == hash)
                    return pin;
            }
        }
        return "";
    }

    // Допоміжний метод: порахувати MD5 довільного рядка (hex у нижньому регістрі).
    public static string Md5Hex(string text)
    {
        using (MD5 md5 = MD5.Create())
            return BitConverter.ToString(md5.ComputeHash(Encoding.ASCII.GetBytes(text)))
                               .Replace("-", "").ToLower();
    }

    public static void Main()
    {
        // Приклади з Codewars
        Console.WriteLine(crack("827ccb0eea8a706c4c34a16891f84e7b")); // 12345
        Console.WriteLine(crack("86aa400b65433b608a9db30070ec60cd")); // 00078

        // Замір часу повного перебору (найгірший випадок — PIN 99999)
        string target = Md5Hex("99999");
        var sw = Stopwatch.StartNew();
        string found = crack(target);
        sw.Stop();
        Console.WriteLine($"Знайдено {found} за {sw.ElapsedMilliseconds} мс " +
                          $"({100000.0 / sw.Elapsed.TotalSeconds:N0} хешів/с)");
    }
}
