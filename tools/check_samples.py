"""Проверка решений на эталонных файлах (символ в символ).

Запускает каждую программу, сравнивает её вывод с эталоном
и печатает отчёт. Используется при подготовке работы.

Запуск из корня репозитория:
    python tools/check_samples.py
"""

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(script, args=None, stdin=None):
    """Запустить программу и вернуть (код возврата, stdout в байтах, stderr)."""
    command = [sys.executable, str(ROOT / script)] + (args or [])
    result = subprocess.run(
        command,
        input=stdin if stdin is not None else b"",
        capture_output=True,
        cwd=str(ROOT),
    )
    return result.returncode, result.stdout, result.stderr.decode("utf-8", "replace")


AUTHOR_LINE = "Anastasia Volkova"

# Имена авторов в эталонных файлах, выданных вместе с методичкой
REFERENCE_AUTHORS = ("Dwight Barnette", "Ivan Ivanov")


def split_report(text):
    """Разбить отчёт на строки, запомнив стиль переводов строк.

    Возвращает пару (строки, описание формата): формат — это "CRLF", "LF"
    или "смешанный", а также признак завершающего перевода строки.
    """
    if "\r\n" in text and "\n" not in text.replace("\r\n", ""):
        style = "CRLF"
    elif "\r\n" in text:
        style = "смешанный"
    else:
        style = "LF"

    ends_with_newline = text.endswith("\r\n") or text.endswith("\n")
    return text.splitlines(), (style, ends_with_newline)


def prepare(lines, collapsed):
    """Заменить строку автора и при необходимости схлопнуть пробелы."""
    prepared = list(lines)

    if prepared:
        first = prepared[0].strip()
        if first in REFERENCE_AUTHORS:
            prepared[0] = AUTHOR_LINE
        elif first.startswith("Programmer: "):
            # В отчёте по осадкам имя автора записано после метки
            author = first[len("Programmer: "):].strip()
            if author in REFERENCE_AUTHORS:
                prepared[0] = "Programmer: " + AUTHOR_LINE

    if collapsed:
        prepared = [" ".join(line.split()) for line in prepared]

    return prepared


def compare(script, args, reference, label, collapsed=False):
    """Сравнить вывод программы с эталонным файлом.

    Проверяется:
        * построчное совпадение отчёта (строка автора может отличаться:
          в эталоне стоит имя автора образца, а по заданию нужно своё);
        * стиль переводов строк (CRLF или LF) и наличие завершающего
          перевода строки.

    Возвращает True, если отчёт совпал.
    """
    reference_text = (ROOT / reference).read_bytes().decode("utf-8", "replace")
    code, output, errors = run(script, args)
    actual_text = output.decode("utf-8", "replace")

    expected_lines, expected_format = split_report(reference_text)
    actual_lines, actual_format = split_report(actual_text)

    expected = prepare(expected_lines, collapsed)
    actual = prepare(actual_lines, collapsed)

    lines_ok = expected == actual
    format_ok = expected_format == actual_format
    ok = lines_ok and format_ok

    suffix = "  (без учёта табуляций)" if collapsed else ""
    print("{status} {label}{suffix}".format(
        status="OK   " if ok else "ОШИБКА", label=label, suffix=suffix))

    if not lines_ok:
        for index in range(max(len(expected), len(actual))):
            left = expected[index] if index < len(expected) else "<нет строки>"
            right = actual[index] if index < len(actual) else "<нет строки>"
            if left != right:
                print("   строка {0}:".format(index + 1))
                print("     эталон: " + repr(left))
                print("     вывод : " + repr(right))
                break

    if not format_ok:
        print("   формат: эталон {0}, вывод {1}".format(
            expected_format, actual_format))
        print("   (стиль переводов строк / завершающий перевод строки)")

    if errors:
        print("   stderr: " + errors.strip().splitlines()[-1])

    return ok


def compare_stdin(script, stdin, expected, label):
    """Сравнить вывод программы, которая читает данные со стандартного ввода."""
    code, output, errors = run(script, stdin=stdin.encode("utf-8"))
    # Переводы строк приводим к "\n": print() на Windows даёт "\r\n"
    actual = output.decode("utf-8", "replace").replace("\r\n", "\n").strip()
    status = "OK   " if actual == expected.strip() else "ОШИБКА"
    print("{status} {label}".format(status=status, label=label))
    if actual != expected.strip():
        print("     ожидалось: " + repr(expected.strip()))
        print("     получено : " + repr(actual))
    if errors:
        print("   stderr: " + errors.strip().splitlines()[-1])
    return actual == expected.strip()


def main():
    failures = 0

    print("--- Lab_2 B1: расстояние по карте ---")
    for number in range(3):
        failures += not compare(
            "Lab_2/B1.py",
            [str(ROOT / "Lab_2/data/B1/inmap{0}.dat".format(number))],
            "Lab_2/data/B1/outmap{0}.dat".format(number),
            "inmap{0}.dat".format(number),
        )

    print("--- Lab_2 B2: фактор охлаждения ветром ---")
    for number in "123":
        failures += not compare(
            "Lab_2/B2.py",
            [str(ROOT / "Lab_2/data/B2/{0}.WCData.txt".format(number))],
            "Lab_2/data/B2/{0}.WindChillReport.txt".format(number),
            "{0}.WCData.txt".format(number),
        )

    print("--- Lab_3 B1: кот и мышь ---")
    for number in "12345":
        failures += not compare(
            "Lab_3/B1.py",
            [str(ROOT / "Lab_3/data/{0}.ChaseData.txt".format(number))],
            "Lab_3/data/{0}.PursuitLog.txt".format(number),
            "{0}.ChaseData.txt".format(number),
        )

    print("--- Lab_4 B1: мониторинг осадков ---")
    for source, reference in [("Precip.txt", "Report.txt"),
                              ("Precip1.txt", "Report1.txt"),
                              ("Precip2.txt", "Report2.txt")]:
        failures += not compare(
            "Lab_4/B1.py",
            [str(ROOT / "Lab_4/data" / source)],
            "Lab_4/data/" + reference,
            source,
        )

    print("--- Lab_5 A4: генетический поиск ---")
    for number in "012":
        # genedata.0.txt записан старым вариантом программы (с табуляциями),
        # поэтому для него дополнительно сравнивается «схлопнутый» текст
        failures += not compare(
            "Lab_5/A4.py",
            [str(ROOT / "Lab_5/data/sequences.{0}.txt".format(number)),
             str(ROOT / "Lab_5/data/commands.{0}.txt".format(number)),
             "-"],
            "Lab_5/data/genedata.{0}.txt".format(number),
            "sequences.{0}.txt".format(number),
            collapsed=(number == "0"),
        )

    print("--- Примеры из методичек (ввод-вывод) ---")
    cases = [
        ("Lab_2/A4.py", "7\n3\n", "7", "A4: 7 и 3"),
        ("Lab_2/A5.py", "10\n2\n", "YES", "A5: 10 и 2"),
        ("Lab_2/A5.py", "10\n3\n", "NO", "A5: 10 и 3"),
        ("Lab_2/A6.py", "3602\n", "1:00:02", "A6: 3602"),
        ("Lab_2/A6.py", "46867\n", "13:01:07", "A6: 46867"),
        ("Lab_2/A6.py", "15\n", "0:00:15", "A6: 15"),
        ("Lab_2/A7.py", "1\n1\n2\n2\n", "YES\nWhite", "A7: (1,1) и (2,2)"),
        ("Lab_2/A7.py", "1\n1\n2\n3\n", "NO", "A7: (1,1) и (2,3)"),
        ("Lab_3/A1.py", "3\n-3\n5\n-2\n", "Yes, IV", "A1: IV четверть"),
        ("Lab_3/A1.py", "3\n3\n5\n-1\n", "No", "A1: разные четверти"),
        ("Lab_3/A2.py", "qwerty11\n",
         "В пароле отсутствуют заглавные буквы\n"
         "В пароле отсутствуют специальные символы", "A2: qwerty11"),
        ("Lab_3/A2.py", "8Yy#*rrT\n", "Надежный пароль", "A2: надежный"),
        ("Lab_3/A3.py", "575\n1250\n",
         "Предыдущее Текущее Использовано К оплате Ср. цена m^3\n"
         "       575    1250         675    42.00         0.06", "A3: 575 и 1250"),
        ("Lab_4/A3.py", "1111111111\n",
         "Общее количество пакетов: 10\n"
         "Количество потерянных пакетов: 0\n"
         "Длина самой длинной последовательности потерянных пакетов: 0\n"
         "Процент потерь: 0.0%\n"
         "Качество связи: отличное", "A3: без потерь"),
        ("Lab_4/A3.py",
         "1101000110100011000001101101000110100000001110101\n",
         "Общее количество пакетов: 49\n"
         "Количество потерянных пакетов: 28\n"
         "Длина самой длинной последовательности потерянных пакетов: 7\n"
         "Процент потерь: 57.1%\n"
         "Качество связи: критическое состояние сети", "A3: 28 потерь из 49"),
        ("Lab_5/A1.py",
         "Падал (куда он там падал) прошлогодний (значит очень старый) снег "
         "(а почему не дождь) () (()).\n",
         "Укороченный текст: Падал прошлогодний снег.", "A1: удаление скобок"),
        ("Lab_5/A2.py",
         "He jests at scars. That never felt a wound!   Hello, friend!   "
         "Are you OK?\n",
         "He jests at scars.\nThat never felt a wound!\nHello, friend!\n"
         "Are you OK?\nПредложений в тексте: 4", "A2: предложения"),
        ("Lab_5/A3.py", "New York City\n", "NYC", "A3: аббревиатура NYC"),
        ("Lab_5/A3.py", "Yanka Kupala State University of Grodno\n", "YKSUG",
         "A3: аббревиатура YKSUG"),
        # Подсказка «Номер карты: » тоже попадает в вывод, когда данные
        # подаются не с клавиатуры, а через стандартный ввод
        ("Lab_4/A4.py", "4111111111111111\n",
         "Номер карты: Номер корректен", "A4: корректный номер"),
        ("Lab_4/A4.py", "4111111111111112\n",
         "Номер карты: Номер некорректен", "A4: номер с ошибкой"),
        ("Lab_4/A4.py", "4111 1111 1111 1111\n",
         "Номер карты: Номер корректен", "A4: номер с пробелами"),
    ]
    for script, stdin, expected, label in cases:
        failures += not compare_stdin(script, stdin, expected, label)

    print()
    if failures:
        print("Проверок с ошибками: {0}".format(failures))
        return 1
    print("Все проверки пройдены.")
    return 0


if __name__ == "__main__":
    sys.exit(main())