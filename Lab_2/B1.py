"""B1. Расстояние по карте.

Условие:
    Программа рассчитывает расстояние между локациями на карте и считывает
    входные данные из файла inmapX.dat.

    Первая строка входного файла содержит два числа, разделённых пробелом:
        * количество мест для посещения (целое число от 1 до 100);
        * масштаб карты (действительное число от 0.0 до 1000.0) —
          количество реальных миль на 1 дюйм на карте.
    Каждая следующая строка содержит одно число — расстояние на карте
    (в дюймах) между двумя соседними локациями.

    Требуется найти расстояние в милях для каждого отрезка и общее
    расстояние, которое придётся проехать, чтобы посетить все локации.

Формат вывода (по образцу outmapX.dat):
    Первая строка  — ваше имя
    Вторая строка  — Simple Map Distance Computations
    Далее таблица: номер отрезка, расстояние на карте, расстояние в милях.
    Все расстояния выводятся с одним знаком после запятой, масштаб — с двумя.

Округление:
    В образцах используется округление «половина вверх»: 9.0 * 0.25 = 2.25
    выводится как 2.3, хотя встроенная функция round(2.25, 1) даёт 2.2
    (округление половины к чётному). Поэтому применяется Decimal с режимом
    ROUND_HALF_UP.

Запуск:
    python B1.py data/B1/inmap0.dat
    python B1.py data/B1/inmap0.dat data/B1/result0.dat
"""

import sys
from decimal import Decimal, ROUND_HALF_UP

AUTHOR = "Anastasia Volkova"          # первая строка отчёта — имя автора
TITLE = "Simple Map Distance Computations"
LINE_WIDTH = 60                       # длина линии-разделителя из символов "="


def round_half_up(value, digits=1):
    """Округлить Decimal до digits знаков, округляя половину вверх.

    Decimal хранит десятичные числа точно, поэтому 2.25 не превращается
    в 2.2499999, как это было бы у числа с плавающей точкой.
    """
    quantum = Decimal(1).scaleb(-digits)          # 10 ** (-digits)
    return value.quantize(quantum, rounding=ROUND_HALF_UP)


def read_map(path):
    """Прочитать файл карты.

    Возвращает пару (scale, measures), где scale — масштаб карты, а
    measures — список расстояний на карте в дюймах.
    """
    with open(path, encoding="utf-8") as source:
        tokens = source.read().split()

    if len(tokens) < 2:
        raise ValueError("В файле нет строки с количеством локаций и масштабом")

    count = int(tokens[0])                        # количество локаций
    scale = Decimal(tokens[1])                    # миль на один дюйм карты
    measures = [Decimal(value) for value in tokens[2:2 + count]]
    return scale, measures


def build_report(scale, measures):
    """Собрать строки отчёта в формате outmapX.dat."""
    miles = [round_half_up(measure * scale) for measure in measures]

    # В образцах общее расстояние — сумма уже округлённых значений
    total = sum(miles, Decimal("0"))

    lines = [
        AUTHOR,
        TITLE,
        "",
        "Map Scale Factor:{:>8.2f} miles per inch".format(scale),
        "",
        "      Map       Mileage",
        "      Measure   Distance",
        "=" * LINE_WIDTH,
    ]

    for number, (measure, mileage) in enumerate(zip(measures, miles), start=1):
        lines.append("#{:>3}{:>7.1f}{:>10.1f}".format(number, measure, mileage))

    lines.append("=" * LINE_WIDTH)
    lines.append("Total Distance:{:>7.1f} miles".format(total))
    lines.append("")
    return lines


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "data/B1/inmap0.dat"
    target = sys.argv[2] if len(sys.argv) > 2 else None

    scale, measures = read_map(source)
    report = "\r\n".join(build_report(scale, measures))

    if target is None:
        # Перевод строки задан явно, чтобы длина строк не зависела от системы
        sys.stdout.buffer.write(report.encode("utf-8"))
        sys.stdout.buffer.flush()
    else:
        # newline="" отключает автопреобразование переводов строк
        with open(target, "w", encoding="utf-8", newline="") as result:
            result.write(report)


if __name__ == "__main__":
    main()