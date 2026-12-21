"""B1. Кот и мышь.

Условие:
    Кот и мышь перемещаются в замкнутом пространстве в форме прямоугольной
    сетки, разделённой на клетки. Каждая клетка помечена парой координат
    (строка, столбец). Если кот и мышь одновременно достигают той же ячейки,
    кот ловит мышь и игра заканчивается.

    Ход указывается парой чисел (dr, dc): на сколько ячеек игрок
    перемещается по вертикали и по горизонтали. Выходить за пределы сетки
    нельзя: игрок «перескакивает» на противоположную сторону.

    Программа считывает данные из файла ChaseData.txt, определяет
    расстояние между игроками, расстояние, пройденное игроками за всю игру,
    а также исход игры — «Кот поймал мышь» или «Мышь сбежала от кота».

Формат входных данных:
    Первая строка — два целых числа: количество строк и столбцов сетки.
    Каждая следующая строка — одна из команд:
        M <r> <c>   начальная позиция мыши (первая команда M) или её ход;
        C <r> <c>   начальная позиция кота (первая команда C) или его ход;
        P           вывести текущее состояние игры.

Формат выходных данных (по образцу X.PursuitLog.txt):
    Cat and Mouse
    (пустая строка)
      Cat        Mouse    Distance
    ------------------------------
    строки состояний игры
    ------------------------------
    (две пустые строки)
    Distance   Mouse    Cat
    <пройденные расстояния>
    (пустая строка)
    Mouse evaded Cat            либо
    Mouse caught at: ( r, c)

Расчёты:
    * расстояние между игроками — манхэттенское: |dr| + |dc|;
    * расстояние, пройденное игроком, — сумма |dr| + |dc| по всем его ходам
      (начальная позиция перемещением не считается, поэтому не учитывается);
    * после поимки игра заканчивается, остальные команды не выполняются.

Запуск:
    python B1.py data/1.ChaseData.txt
    python B1.py data/1.ChaseData.txt data/1.PursuitLog.txt
"""

import sys

TITLE = "Cat and Mouse"
SEPARATOR = "-" * 30
UNKNOWN = "( ?, ?)"              # позиция игрока пока неизвестна

MOUSE = "M"
CAT = "C"


def wrap(value, size):
    """Перенести координату на противоположную сторону сетки при выходе."""
    while value < 1:
        value += size
    while value > size:
        value -= size
    return value


def format_cell(position):
    """Записать клетку как ( r, c) или ( ?, ?), если позиция неизвестна."""
    if position is None:
        return UNKNOWN
    return "({:>2},{:>2})".format(position[0], position[1])


def manhattan(first, second):
    """Расстояние между клетками по строкам и столбцам."""
    return abs(first[0] - second[0]) + abs(first[1] - second[1])


class Game:
    """Состояние игры «Кот и мышь»."""

    def __init__(self, rows, columns):
        self.rows = rows
        self.columns = columns

        self.mouse = None            # (строка, столбец) или None
        self.cat = None
        self.travelled = {MOUSE: 0, CAT: 0}   # пройденное расстояние игроков
        self.caught_at = None        # клетка, где кот поймал мышь

    def apply(self, player, first, second):
        """Выполнить команду игрока и вернуть True, если игра закончилась."""
        start = self.mouse if player == MOUSE else self.cat

        if start is None:
            # Первая команда игрока задаёт начальную позицию, а не ход
            position = (first, second)
        else:
            position = (wrap(start[0] + first, self.rows),
                        wrap(start[1] + second, self.columns))
            self.travelled[player] += abs(first) + abs(second)

        if player == MOUSE:
            self.mouse = position
        else:
            self.cat = position

        if self.mouse is not None and self.mouse == self.cat:
            self.caught_at = position
            return True
        return False

    def state_line(self):
        """Строка таблицы с текущими позициями и расстоянием между ними."""
        line = format_cell(self.cat) + "     " + format_cell(self.mouse)
        if self.cat is not None and self.mouse is not None:
            line += "{:>8}".format(manhattan(self.cat, self.mouse))
        return line

    def report(self, states):
        """Собрать строки отчёта в формате X.PursuitLog.txt."""
        lines = [
            TITLE,
            "",
            "  Cat        Mouse    Distance",
            SEPARATOR,
        ]
        lines.extend(states)
        lines.extend([
            SEPARATOR,
            "",
            "",
            "Distance   Mouse    Cat",
            "{:>16}{:>7}".format(self.travelled[MOUSE], self.travelled[CAT]),
            "",
        ])

        if self.caught_at is None:
            lines.append("Mouse evaded Cat")
        else:
            lines.append("Mouse caught at: " + format_cell(self.caught_at))
        lines.append("")
        return lines


def play(lines):
    """Выполнить команды из файла; вернуть игру и строки состояний."""
    rows, columns = (int(value) for value in lines[0].split())
    game = Game(rows, columns)
    states = []

    for line in lines[1:]:
        parts = line.split()
        if not parts:
            continue

        if game.caught_at is not None:
            break                     # игра закончена — команды не выполняются

        command = parts[0]
        if command == "P":
            states.append(game.state_line())
        elif command in (MOUSE, CAT) and len(parts) >= 3:
            game.apply(command, int(parts[1]), int(parts[2]))

    return game, states


def main():
    source = sys.argv[1] if len(sys.argv) > 1 else "data/1.ChaseData.txt"
    target = sys.argv[2] if len(sys.argv) > 2 else None

    with open(source, encoding="utf-8") as data:
        lines = data.read().splitlines()

    game, states = play(lines)
    report = "\r\n".join(game.report(states))

    sys.stdout.buffer.write(report.encode("utf-8"))
    sys.stdout.buffer.flush()

    if target is not None:
        with open(target, "w", encoding="utf-8", newline="") as result:
            result.write(report)


if __name__ == "__main__":
    main()