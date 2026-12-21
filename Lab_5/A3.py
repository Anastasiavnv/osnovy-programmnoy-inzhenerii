"""A3. Аббревиатура из первых букв слов.

Условие:
    Исходный текст состоит из слов, разделённых пробелом. Требуется
    получить строку, которая состоит только из первых букв каждого слова
    (аббревиатура). Дополнительные условия:
        * все буквы аббревиатуры должны быть в верхнем регистре;
        * в аббревиатуру не включаются первые буквы слов, длина которых
          меньше 3.

Пример:
    Ввод: New York City
    Вывод: NYC
    Ввод: Yanka Kupala State University of Grodno
    Вывод: YKSUG
"""

MIN_WORD_LENGTH = 3          # слова короче трёх букв не учитываются


def make_abbreviation(text):
    """Собрать аббревиатуру из первых букв достаточно длинных слов."""
    letters = [
        word[0].upper()
        for word in text.split()
        if len(word) >= MIN_WORD_LENGTH
    ]
    return "".join(letters)


def main():
    text = input()
    print(make_abbreviation(text))


if __name__ == "__main__":
    main()