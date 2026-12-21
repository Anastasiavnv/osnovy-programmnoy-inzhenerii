"""A2. Фигуры из символов с помощью вложенных циклов.

Условие:
    Используя вложенные циклы, изобразите:
        * прямоугольник размером n x m (размеры вводятся с клавиатуры);
        * правый треугольник, состоящий из n строк;
        * рамку размером n x m.

    Дополнительно реализованы функции отрисовки каждой фигуры: функция
    принимает размеры фигуры и символ, которым она рисуется.

Пример вывода (n = 5, m = 10):
    ПРЯМОУГОЛЬНИК 5x10:
    ##########
    ...
    ПРАВЫЙ ТРЕУГОЛЬНИК:
    #
    ##
    ###
    ####
    #####
    РАМКА 5*10:
    ##########
    #        #
    #        #
    #        #
    ##########
"""

SYMBOL = "#"


def draw_rectangle(rows, columns, symbol=SYMBOL):
    """Прямоугольник rows x columns.

    Внешний цикл перебирает строки, внутренний — столбцы. end="" нужен,
    чтобы print() не переводил курсор на новую строку после каждого символа.
    """
    for _ in range(rows):
        for _ in range(columns):
            print(symbol, end="")
        print()                           # перевод строки после ряда


def draw_right_triangle(rows, symbol=SYMBOL):
    """Правый треугольник: в строке с номером i печатается i символов."""
    for row in range(1, rows + 1):
        for _ in range(row):
            print(symbol, end="")
        print()


def draw_frame(rows, columns, symbol=SYMBOL):
    """Рамка rows x columns: символы только по периметру."""
    for row in range(rows):
        for column in range(columns):
            # Символ печатается на первой/последней строке и в крайних столбцах
            on_border = (row == 0 or row == rows - 1
                         or column == 0 or column == columns - 1)
            print(symbol if on_border else " ", end="")
        print()


def main():
    rows = int(input("Количество строк n = "))
    columns = int(input("Количество столбцов m = "))

    print("ПРЯМОУГОЛЬНИК {}x{}:".format(rows, columns))
    draw_rectangle(rows, columns)

    print("ПРАВЫЙ ТРЕУГОЛЬНИК:")
    draw_right_triangle(rows)

    print("РАМКА {}*{}:".format(rows, columns))
    draw_frame(rows, columns)


if __name__ == "__main__":
    main()