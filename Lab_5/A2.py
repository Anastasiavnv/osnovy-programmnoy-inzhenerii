r"""A2. Разбиение текста на предложения.

Условие:
    Дан текст, состоящий из предложений. Предложения текста заканчиваются
    символами точка, восклицательный или вопросительный знак. Найдите
    количество предложений в тексте и выведите все предложения на экран,
    по одному в каждой строке. Учтите, что между предложениями может быть
    более одного пробельного символа. Лишние пробелы выводить не надо.

Пример:
    Ввод:
    He jests at scars. That never felt a wound!        Hello, friend!    Are you OK?
    Вывод:
    He jests at scars.
    That never felt a wound!
    Hello, friend!
    Are you OK?
    Предложений в тексте: 4

Идея решения:
    Текст делится по границе, которая стоит сразу после знака конца
    предложения и состоит из одного или нескольких пробельных символов:
        (?<=[.?!])  — просмотр назад: позиция после . ? !
        \s+         — один или несколько пробельных символов
    Просмотр назад (?<=...) нужен потому, что сам знак конца предложения
    должен остаться в конце предыдущего предложения.
"""

import re

SENTENCE_END = ".?!"
SPLIT_PATTERN = re.compile(r"(?<=[.?!])\s+")


def split_sentences(text):
    """Разбить текст на предложения без лишних пробелов."""
    text = text.strip()
    if not text:
        return []

    sentences = []
    for part in SPLIT_PATTERN.split(text):
        # Внутри предложения тоже могут быть лишние пробелы
        sentence = re.sub(r"\s+", " ", part).strip()
        if sentence:
            sentences.append(sentence)
    return sentences


def main():
    text = input()
    sentences = split_sentences(text)

    for sentence in sentences:
        print(sentence)
    print("Предложений в тексте: {}".format(len(sentences)))


if __name__ == "__main__":
    main()