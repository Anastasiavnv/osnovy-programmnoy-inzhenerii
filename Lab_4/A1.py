"""A1. Тренажёр для изучения таблицы умножения.

Условие:
    Программа задаёт N случайных примеров на умножение, ожидает ответа
    пользователя на каждый пример, подсчитывает количество правильных
    ответов, затраченное время на каждый пример и на все примеры.
    После решения всех примеров выдаётся подробная статистика:
        * общее время, затраченное на ответы (сек.);
        * среднее время на один пример (сек.);
        * количество правильных ответов;
        * процент правильных ответов.

    Если пользователь вводит ответ, не являющийся целым числом, программа
    повторяет тот же пример, пока не будет введено целое число.

Пример работы:
    Введите количество примеров: 5
    Вопрос 1/5
    2 × 7 = 15
    Неверно! Правильно: 14 (Время: 2.9 сек)
    Вопрос 3/5
    4 × 3 = qwerty
    Пожалуйста, введите целое число!
    4 × 3 = 12
    Верно! (Время: 19.3 сек)
    ==================================================
    СТАТИСТИКА:
    ==================================================
    Общее время: 43.5 секунд
    Среднее время на вопрос: 8.7 сек
    Правильных ответов: 4/5
    Процент правильных: 80.0%
"""

import random
import time

MIN_FACTOR = 2          # 1 не используем: умножение на 1 слишком простое
MAX_FACTOR = 9


def read_examples_count():
    """Спросить количество примеров (целое положительное число)."""
    while True:
        try:
            count = int(input("Введите количество примеров: "))
        except ValueError:
            print("Пожалуйста, введите целое число!")
            continue

        if count > 0:
            return count
        print("Количество примеров должно быть положительным!")


def ask_example(first, second):
    """Задать один пример и вернуть пару (ответ верный, время в секундах).

    Пока пользователь не введёт целое число, тот же пример повторяется.
    """
    start_time = time.time()

    while True:
        try:
            answer = int(input("{} × {} = ".format(first, second)))
            break
        except ValueError:
            # Отлавливаем нечисловой ввод и просим повторить
            print("Пожалуйста, введите целое число!")

    spent = time.time() - start_time
    return answer == first * second, spent


def print_statistics(total_time, correct, count):
    """Вывести итоговую статистику по всем примерам."""
    line = "=" * 50
    print(line)
    print("СТАТИСТИКА:")
    print(line)
    print("Общее время: {:.1f} секунд".format(total_time))
    print("Среднее время на вопрос: {:.1f} сек".format(total_time / count))
    print("Правильных ответов: {}/{}".format(correct, count))
    print("Процент правильных: {:.1f}%".format(correct / count * 100))


def main():
    count = read_examples_count()
    correct = 0
    total_time = 0.0

    for number in range(1, count + 1):
        first = random.randint(MIN_FACTOR, MAX_FACTOR)
        second = random.randint(MIN_FACTOR, MAX_FACTOR)

        print("Вопрос {}/{}".format(number, count))
        is_correct, spent = ask_example(first, second)
        total_time += spent

        if is_correct:
            correct += 1
            print("Верно! (Время: {:.1f} сек)".format(spent))
        else:
            print("Неверно! Правильно: {} (Время: {:.1f} сек)".format(
                first * second, spent))

    print_statistics(total_time, correct, count)


if __name__ == "__main__":
    main()