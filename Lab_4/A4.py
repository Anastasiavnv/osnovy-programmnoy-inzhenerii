"""A4. Валидатор номеров кредитных карт.

Условие:
    Решите задачу «Валидатор номеров кредитных карт», продемонстрированную
    в лекции 6 «Функции в Python. Аргументы и параметры функции».
    Разберитесь в примере решения и исправьте найденные ошибки.

Алгоритм Луна:
    1. Цифры удваиваются через одну, начиная с предпоследней (то есть
       каждая вторая при просмотре справа налево, не считая последней).
    2. Если удвоенная цифра больше 9, из неё вычитают 9.
    3. Номер корректен, если сумма всех цифр делится на 10.

Исправления по сравнению с примером из лекции:
    * номер очищается от пробелов и дефисов, которые часто разделяют
      группы цифр: "4111 1111 1111 1111" тоже должен проверяться;
    * проверяется, что в номере только цифры: иначе int() упадёт
      с исключением, а пользователь не увидит понятного ответа;
    * проверяется разумная длина номера (13..19 цифр).

Запуск:
    python A4.py                       (номер вводится с клавиатуры)
    python A4.py 4111111111111111      (номер передаётся параметром)
"""

import sys

MIN_DIGITS = 13          # допустимая длина номера карты
MAX_DIGITS = 19
SEPARATORS = " -"        # символы, которые не учитываются в номере

VALID_MESSAGE = "Номер корректен"
INVALID_MESSAGE = "Номер некорректен"


def clean_number(number):
    """Убрать из номера пробелы и дефисы."""
    return "".join(symbol for symbol in number if symbol not in SEPARATORS)


def is_digits_only(number):
    """Проверить, что строка непустая и состоит только из цифр."""
    return bool(number) and all(symbol.isdigit() for symbol in number)


def luhn_sum(number):
    """Сумма цифр номера по алгоритму Луна."""
    total = 0

    # Перебираем цифры справа налево: последняя (контрольная) не удваивается
    for index, symbol in enumerate(reversed(number)):
        digit = int(symbol)
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9
        total += digit

    return total


def is_valid_card(number):
    """Проверить корректность номера карты."""
    digits = clean_number(number)

    if not is_digits_only(digits):
        return False
    if not MIN_DIGITS <= len(digits) <= MAX_DIGITS:
        return False

    return luhn_sum(digits) % 10 == 0


def main():
    if len(sys.argv) > 1:
        number = sys.argv[1]
    else:
        number = input("Номер карты: ")

    print(VALID_MESSAGE if is_valid_card(number) else INVALID_MESSAGE)


if __name__ == "__main__":
    main()