"""B1. Мониторинг осадков.

Условие:
    Национальный центр климатических данных нанял Вас для написания
    программы, генерирующей отчёт по суточным объёмам осадков. Компьютерный
    сбой привёл к тому, что некоторые данные в исходных файлах отображаются
    в неправильном порядке, потеряны или имеют неверно записанную дату.
    Необходимо распознать ошибки в файле данных и отобразить сводку о
    суточных объёмах осадков за указанный месяц.

Входной файл Precip.txt:
    Строка 1 — служебная информация, не обрабатывается;
    Строка 2 — местоположение метеостанции;
    Строка 3 — полное название месяца (с заглавной буквы) и через запятую год;
    Строки 4 и далее — день и количество осадков в дюймах.

    Возможны ошибки двух типов:
        Invalid  — день недопустим для указанного месяца;
        Repeated — файл содержит несколько записей для одного дня.
    Для каждой ошибки выводится номер строки, в которой она обнаружена.
    При повторной записи дня сохраняется первое встреченное значение.

Выходной файл Report.txt:
    Строки 1-2 — программист и проект;
    строка 3    — пустая;
    строка 4    — местоположение, месяц и год;
    строка 5    — пустая;
    далее       — список ошибок (если они есть), гистограмма осадков,
                  минимум, максимум и среднее.

    Гистограмма: день и количество осадков с двумя знаками после запятой,
    затем одна звёздочка на каждые 0.25 дюйма или их часть
    (0.01-0.25 — одна звезда, 0.26-0.50 — две и т. д.).
    Если данных за день нет, вместо количества выводится "NA".
    Среднее количество осадков считается по всем дням месяца, включая дни
    без данных (поэтому оно получается «размазанным» по месяцу).

Запуск:
    python B1.py data/Precip.txt
    python B1.py data/Precip.txt data/Report.txt
"""

import calendar
import math
import sys

PROGRAMMER = "Anastasia Volkova"          # первая строка отчёта
PROJECT = "CS 1044 Project 5 Fall 2008"   # вторая строка отчёта

MONTHS = {
    "January": 1, "February": 2, "March": 3, "April": 4,
    "May": 5, "June": 6, "July": 7, "August": 8,
    "September": 9, "October": 10, "November": 11, "December": 12,
}

INCH_STEP = 0.25          # одна звёздочка на 0.25 дюйма осадков
NA = "NA"                 # данных за день нет


def read_source(path):
    """Прочитать входной файл.

    Возвращает (местоположение, название месяца, год, номер месяца, записи),
    где записи — список пар (день, количество осадков).
    """
    with open(path, encoding="utf-8") as source:
        lines = source.read().splitlines()

    location = lines[1].strip()
    month_name, year_text = [part.strip() for part in lines[2].split(",")]

    entries = []
    for line in lines[3:]:
        if not line.strip():
            continue
        # Разделителем может быть как пробел, так и табуляция
        day_text, amount_text = line.split()[:2]
        entries.append((int(day_text), float(amount_text)))

    return location, month_name, int(year_text), MONTHS[month_name], entries


def collect_data(entries, days_in_month):
    """Разложить записи по дням и собрать список ошибок.

    Возвращает (amounts, errors): amounts — словарь «день -> осадки»,
    errors — список (тип ошибки, день, номер строки).
    """
    amounts = {}
    errors = []

    for line_number, (day, amount) in enumerate(entries, start=4):
        if day < 1 or day > days_in_month:
            errors.append(("Invalid", day, line_number))
        elif day in amounts:
            errors.append(("Repeated", day, line_number))
        else:
            amounts[day] = amount

    return amounts, errors


def star_count(amount):
    """Количество звёздочек: одна на каждые 0.25 дюйма или их часть.

    round(..., 9) убирает погрешность двоичной арифметики: без него
    0.5 / 0.25 могло бы дать 1.9999999 и лишнюю звезду.
    """
    return int(math.ceil(round(amount / INCH_STEP, 9)))


def graph_line(day, amount):
    """Строка гистограммы для одного дня."""
    if amount is None:
        return "{:>3}{:>7}".format(day, NA)
    return "{:>3}{:>7.2f} {}".format(day, amount, "*" * star_count(amount))


def build_report(location, month_name, year, days_in_month, amounts, errors):
    """Собрать строки отчёта в формате Report.txt."""
    lines = [
        "Programmer: " + PROGRAMMER,
        PROJECT,
        "",
        "Precipitation report for {} during {}, {}".format(
            location, month_name, year),
        "",
    ]

    if errors:
        lines.append("{:<14}{:>3}{:>11}".format("Error", "Day", "Line"))
        for kind, day, line_number in errors:
            lines.append("{:<14}{:>3}{:>11}".format(kind, day, line_number))
        lines.append("")

    lines.append("Day Amount Graph")
    for day in range(1, days_in_month + 1):
        lines.append(graph_line(day, amounts.get(day)))

    lines.append("")
    lines.append("Minimum     Maximum     Average")

    if amounts:
        minimum = min(amounts.values())
        maximum = max(amounts.values())
        average = sum(amounts.values()) / days_in_month
        lines.append("{:>7.2f}{:>12.2f}{:>12.2f}".format(minimum, maximum, average))
    else:
        lines.append("{:>7}{:>12}{:>12}".format(NA, NA, NA))

    lines.append("")
    return lines


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "data/Precip.txt"
    target = sys.argv[2] if len(sys.argv) > 2 else None

    location, month_name, year, month, entries = read_source(source)
    days_in_month = calendar.monthrange(year, month)[1]     # 28..31
    amounts, errors = collect_data(entries, days_in_month)

    report = "\r\n".join(
        build_report(location, month_name, year, days_in_month, amounts, errors))

    if target is None:
        sys.stdout.buffer.write(report.encode("utf-8"))
        sys.stdout.buffer.flush()
    else:
        with open(target, "w", encoding="utf-8", newline="") as result:
            result.write(report)


if __name__ == "__main__":
    main()