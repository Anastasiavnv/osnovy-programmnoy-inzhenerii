"""A4. Генетический поиск.

Условие:
    Белок — это цепочка аминокислот. Каждой из 20 аминокислот сопоставлена
    буква латинского алфавита (G — глицин, L — лейцин, A — аланин и т. д.).

    Используются два входных файла:
        sequences.txt — генетические данные: название белка, название
                        организма и цепочка аминокислот (разделитель —
                        символ табуляции);
        commands.txt  — операции, которые нужно выполнить.

    Цепочка может быть закодирована алгоритмом RLE (кодирование повторов):
    серия из трёх и более одинаковых букв заменяется цифрой (длиной серии)
    и буквой. Например, "AAAAAAAATATTTCGCTTTTCAAAAAT" -> "8ATA3TCGC4TC5AT".
    Серии из одной-двух букв не кодируются, серий длиннее 9 букв нет.

    Операции:
        search <tab> последовательность
            найти белки, содержащие последовательность. Параметр тоже может
            быть закодирован RLE. Для каждого найденного белка вывести
            название организма и название белка; если совпадений нет —
            вывести NOT FOUND.
        diff <tab> белок 1 <tab> белок 2
            сколько аминокислот нужно заменить, чтобы превратить белок 1
            в белок 2, то есть количество позиций, в которых цепочки
            различаются. Длины цепочек обычно разные: цепочка считается
            выровненной с начала, «лишний» хвост более длинного белка целиком
            идёт в различия. Если белок не найден — MISSING: <имя>.
        mode <tab> название белка
            самая частая аминокислота белка и количество её вхождений;
            при равенстве частот выводится первая по алфавиту.
            Если белок не найден — MISSING: <имя>.

    Результат записывается в файл genedata.txt: имя автора, заголовок
    "Genetic Searching", далее блоки по операциям, разделённые линией
    из 74 дефисов. Номер операции — три цифры с ведущими нулями.
    В выходном файле RLE не используется: параметр FK3I печатается как FKIII.

Запуск:
    python A4.py data/sequences.0.txt data/commands.0.txt
    python A4.py data/sequences.0.txt data/commands.0.txt result.txt
"""

import sys
from collections import Counter

AUTHOR = "Anastasia Volkova"        # первая строка выходного файла
TITLE = "Genetic Searching"         # вторая строка выходного файла
SEPARATOR = "-" * 74                # разделитель блоков операций
ORGANISM_WIDTH = 25                 # ширина колонки organism
ORGANISM_GAP = 5                    # минимум пробелов до колонки protein
MODE_GAP = " " * 10                 # промежуток между буквой и количеством


def decode_rle(chain):
    """Расшифровать RLE-цепочку: "FK3I" -> "FKIII"."""
    result = []
    index = 0

    while index < len(chain):
        symbol = chain[index]
        if symbol.isdigit():
            # Цифра стоит перед буквой и задаёт число её повторов
            result.append(chain[index + 1] * int(symbol))
            index += 2
        else:
            result.append(symbol)
            index += 1

    return "".join(result)


def read_sequences(path):
    """Прочитать белки: словарь «название белка» -> (организм, цепочка)."""
    proteins = {}

    with open(path, encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            name, organism, chain = line.rstrip("\n").split("\t")
            proteins[name] = (organism, decode_rle(chain))

    return proteins


def read_commands(path):
    """Прочитать команды: список пар (операция, список аргументов)."""
    commands = []

    with open(path, encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            parts = line.rstrip("\n").split("\t")
            commands.append((parts[0], parts[1:]))

    return commands


def table_row(organism, protein):
    """Строка таблицы: organism в колонке шириной не меньше 25 символов.

    До названия белка всегда остаётся не меньше пяти пробелов, поэтому
    длинные названия организмов не «прилипают» к названию белка.
    """
    width = max(ORGANISM_WIDTH, len(organism) + ORGANISM_GAP)
    return organism.ljust(width) + protein


def do_search(proteins, sequence):
    """Операция search: вывести белки, содержащие последовательность."""
    lines = [table_row("organism", "protein")]
    found = False

    for name, (organism, chain) in proteins.items():
        if sequence in chain:
            found = True
            lines.append(table_row(organism, name))

    if not found:
        lines.append("NOT FOUND")

    return lines


def count_differences(first_chain, second_chain):
    """Сколько позиций различаются у двух цепочек.

    Цепочки выравниваются с начала: совпавшие позиции не считаются,
    несовпавшие и «лишний» хвост более длинной цепочки — считаются.
    """
    matches = sum(1 for a, b in zip(first_chain, second_chain) if a == b)
    return max(len(first_chain), len(second_chain)) - matches


def do_diff(proteins, first_name, second_name):
    """Операция diff: число различающихся позиций двух белков."""
    lines = ["amino-acids difference:"]

    missing = [name for name in (first_name, second_name) if name not in proteins]
    if missing:
        lines.append("MISSING: " + ", ".join(missing))
        return lines

    differences = count_differences(proteins[first_name][1], proteins[second_name][1])
    lines.append(str(differences))
    return lines


def do_mode(proteins, name):
    """Операция mode: самая частая аминокислота белка."""
    lines = ["amino-acid occurs:"]

    if name not in proteins:
        lines.append("MISSING: " + name)
        return lines

    counts = Counter(proteins[name][1])
    # Сначала большее количество, при равенстве — первая по алфавиту
    letter, amount = min(counts.items(), key=lambda item: (-item[1], item[0]))
    lines.append(letter + MODE_GAP + str(amount))
    return lines


def build_report(proteins, commands):
    """Выполнить все команды и собрать строки выходного файла."""
    lines = [AUTHOR, TITLE, SEPARATOR]

    for number, (operation, arguments) in enumerate(commands, start=1):
        prefix = "{:03d}   ".format(number)

        if operation == "search":
            sequence = decode_rle(arguments[0])
            lines.append(prefix + "search   " + sequence)
            lines.extend(do_search(proteins, sequence))
        elif operation == "diff":
            first_name, second_name = arguments[0], arguments[1]
            lines.append(prefix + "diff   " + first_name + "   " + second_name)
            lines.extend(do_diff(proteins, first_name, second_name))
        elif operation == "mode":
            name = arguments[0]
            lines.append(prefix + "mode   " + name)
            lines.extend(do_mode(proteins, name))

        lines.append(SEPARATOR)

    return lines


def main():
    if len(sys.argv) >= 3:
        sequences_path, commands_path = sys.argv[1], sys.argv[2]
    else:
        sequences_path = "data/sequences.0.txt"
        commands_path = "data/commands.0.txt"

    proteins = read_sequences(sequences_path)
    commands = read_commands(commands_path)
    # Образцы genedata*.txt заканчиваются переводом строки
    report = "\n".join(build_report(proteins, commands)) + "\n"

    # Признак "-" означает «вывести на экран» — так программу запускает
    # проверочный скрипт tools/check_samples.py
    target = sys.argv[3] if len(sys.argv) > 3 else "genedata.txt"

    if target == "-":
        sys.stdout.buffer.write(report.encode("utf-8"))
        sys.stdout.buffer.flush()
    else:
        with open(target, "w", encoding="utf-8", newline="\n") as result:
            result.write(report)


if __name__ == "__main__":
    main()