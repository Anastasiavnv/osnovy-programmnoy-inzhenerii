"""B2. Фактор охлаждения ветром (Wind Chill).

Условие:
    Программа читает данные из входного файла X.WCData.txt и вычисляет
    WC-эффект (WC Effect), а также среднюю скорректированную температуру,
    основанную на наблюдениях. Результат записывается в файл
    X.WindChillReport.txt в формате образца.

Формат входного файла:
    Первая строка  — заголовки столбцов таблицы;
    Вторая строка  — линия из дефисов, данных не содержит;
    Третья и следующие — время наблюдения HH:MM:SS, температура воздуха
    в градусах Фаренгейта (целое число) и наблюдаемая скорость ветра
    в милях в час (целое положительное число).

Формула (из методички):
    WC = 35.74 + 0.6125 * TF + (0.4275 * TF - 35.75) * V ** 0.16
    WC-эффект = WC - TF

    Коэффициент именно 0.6125: с ним все строки эталонных отчётов
    X.WindChillReport.txt совпадают символ в символ. В известной
    «стандартной» записи формулы стоит 0.6215, но она дала бы другие
    значения, поэтому здесь используется коэффициент из методички.

Запуск:
    python B2.py data/B2/1.WCData.txt
    python B2.py data/B2/1.WCData.txt data/B2/1.WindChillReport.txt
"""

import sys
from decimal import Decimal, ROUND_HALF_UP

NAME = "Anastasia Volkova"        # первая строка отчёта — имя автора
TITLE = "Wind Chill Report"
LINE_WIDTH = 30                   # длина линии-разделителя из символов "-"


def half_up(value, digits=1):
    """Округление «половина вверх» до digits знаков после запятой."""
    quantum = Decimal(1).scaleb(-digits)                  # 10 ** (-digits)
    return Decimal(repr(float(value))).quantize(quantum, rounding=ROUND_HALF_UP)


def wind_chill(temp_f, wind_mph):
    """Вычислить кажущуюся температуру (WC temp) по Фаренгейту."""
    return 35.74 + 0.6125 * temp_f + (0.4275 * temp_f - 35.75) * wind_mph ** 0.16


def read_observations(path):
    """Прочитать наблюдения: список (время, температура F, скорость ветра)."""
    observations = []

    with open(path, encoding="utf-8") as source:
        lines = source.read().splitlines()

    # Первые две строки — заголовок и линия из дефисов, они не обрабатываются
    for line in lines[2:]:
        if not line.strip():
            continue
        time, temperature, wind = line.split()
        observations.append((time, int(temperature), int(wind)))

    return observations


def build_report(observations):
    """Собрать строки отчёта в формате X.WindChillReport.txt."""
    lines = [
        "Time     WC temp     WC Effect",
        "-" * LINE_WIDTH,
    ]

    temperatures = []
    for time, temperature, wind in observations:
        wc_temp = wind_chill(temperature, wind)
        effect = wc_temp - temperature            # поправка на ветер
        temperatures.append(wc_temp)
        lines.append("{}{:>8.1f}{:>14.1f}".format(
            time, half_up(wc_temp), half_up(effect)))

    lines.append("-" * LINE_WIDTH)
    lines.append("")

    if temperatures:
        # Среднее считается по значениям до округления, затем округляется
        average = half_up(sum(temperatures) / len(temperatures))
        lines.append(
            "The average adjusted temperature, based on {} observations, was {}".format(
                len(temperatures), average))
    else:
        lines.append(
            "The average adjusted temperature, based on 0 observations, was NA")

    lines.append("")
    return lines


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "data/B2/1.WCData.txt"
    if len(sys.argv) > 2:
        target = sys.argv[2]
    else:                                    # 1.WCData.txt -> 1.WindChillReport.txt
        target = source.replace("WCData", "WindChillReport")

    observations = read_observations(source)
    report = "\n".join(build_report(observations))

    # В образцах переводы строк LF и файл заканчивается одним символом новой строки
    sys.stdout.buffer.write(report.encode("utf-8"))
    sys.stdout.buffer.flush()

    with open(target, "w", encoding="utf-8", newline="") as result:
        result.write(report)


if __name__ == "__main__":
    main()