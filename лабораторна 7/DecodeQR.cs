// Лабораторна 7. Decode the QR-Code (Codewars).
// Декодування QR-коду версії 1 (21x21), байтовий режим, маска 0 ((x+y)%2==0),
// без обробки корекції помилок («сферичний кінь у вакуумі» — все розпізналось ідеально).
//
// Клас CodeWars.Scanner — саме той код, що прийнятий на Codewars (усі тести пройдено).

using System;
using System.Text;

public class CodeWars
{
    public static string Scanner(int[][] qr)
    {
        const int N = 21;

        // Функційні модулі (пошукові квадрати + роздільники + таймінг + зони формату +
        // темний модуль) не несуть даних і пропускаються при зчитуванні.
        Func<int, int, bool> reserved = (r, c) =>
        {
            if (r <= 8 && c <= 8) return true;    // верхній-лівий пошуковий квадрат
            if (r <= 8 && c >= 13) return true;   // верхній-правий
            if (r >= 13 && c <= 8) return true;   // нижній-лівий (+ темний модуль)
            if (r == 6 || c == 6) return true;    // таймінг-патерни
            return false;
        };

        // Обхід зиґзаґом: парами колонок справа наліво, у кожній парі знизу вгору /
        // згори вниз по черзі, пропускаючи вертикальний таймінг (колонка 6).
        var bits = new StringBuilder();
        int col = N - 1;
        bool upward = true;
        while (col > 0)
        {
            if (col == 6) col -= 1;
            if (upward)
            {
                for (int r = N - 1; r >= 0; r--)
                    for (int k = 0; k < 2; k++) Add(r, col - k);
            }
            else
            {
                for (int r = 0; r < N; r++)
                    for (int k = 0; k < 2; k++) Add(r, col - k);
            }
            upward = !upward;
            col -= 2;
        }

        // Локальна функція: зчитати один модуль із застосуванням маски.
        void Add(int r, int c)
        {
            if (reserved(r, c)) return;
            int v = qr[r][c];
            if ((r + c) % 2 == 0) v ^= 1;         // маска 0: інвертуємо
            bits.Append(v);
        }

        string s = bits.ToString();
        // 4 біти — режим (байтовий, ігноруємо); 8 біт — довжина слова; далі по 8 біт на символ.
        int length = Convert.ToInt32(s.Substring(4, 8), 2);
        var sb = new StringBuilder();
        for (int i = 0; i < length; i++)
            sb.Append((char)Convert.ToInt32(s.Substring(12 + i * 8, 8), 2));
        return sb.ToString();
    }
}
