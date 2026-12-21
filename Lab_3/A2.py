"""A2. Проверка пароля на надёжность.

Условие:
    Требования к надёжному паролю:
        * длина пароля — 8 символов;
        * в пароле должны быть заглавные и строчные буквы, цифры
          и специальные символы из набора  *  -  #.

    В случае ввода надёжного пароля выведите «Надежный пароль».
    В остальных случаях выведите все ошибки из списка:
        Длина пароля не равна 8
        В пароле отсутствуют заглавные буквы
        В пароле отсутствуют строчные буквы
        В пароле отсутствуют цифры
        В пароле отсутствуют специальные символы
        В пароле используются непредусмотренные символы

Пример:
    Ввод: qwerty11
    Вывод: В пароле отсутствуют заглавные буквы
           В пароле отсутствуют специальные символы
"""

import string

SPECIAL = "*-#"          # допустимые специальные символы
ALLOWED = string.ascii_uppercase + string.ascii_lowercase + string.digits + SPECIAL


def find_errors(password):
    """Собрать список всех нарушений требований к паролю."""
    errors = []

    if len(password) != 8:
        errors.append("Длина пароля не равна 8")

    # Если пароль совпал с версией в нижнем регистре, заглавных букв нет
    if password == password.lower():
        errors.append("В пароле отсутствуют заглавные буквы")

    # Если пароль совпал с версией в верхнем регистре, строчных букв нет
    if password == password.upper():
        errors.append("В пароле отсутствуют строчные буквы")

    if not any(symbol.isdigit() for symbol in password):
        errors.append("В пароле отсутствуют цифры")

    if not any(symbol in SPECIAL for symbol in password):
        errors.append("В пароле отсутствуют специальные символы")

    # Каждый символ должен входить в строку допустимых символов
    if not all(symbol in ALLOWED for symbol in password):
        errors.append("В пароле используются непредусмотренные символы")

    return errors


def main():
    password = input()
    errors = find_errors(password)

    if errors:
        for message in errors:
            print(message)
    else:
        print("Надежный пароль")


if __name__ == "__main__":
    main()