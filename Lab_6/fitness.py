"""Практическая работа 6. Обработка, анализ и визуализация данных.

Условие:
    Данные фитнес-трекера представлены в формате XML. Даны два файла:
        * users.xml    — данные о пользователях: уникальный идентификатор
                         user_id, имя name, возраст age, вес weight,
                         уровень подготовки fitness_level
                         (продвинутый, средний, начальный);
        * workouts.xml — данные о тренировках: идентификатор тренировки
                         workout_id, идентификатор пользователя user_id,
                         дата date (ГГГГ-ММ-ДД), тип type (бег, ходьба,
                         велосипед, плавание, силовая тренировка),
                         продолжительность duration в минутах,
                         дистанция distance в км (0 для силовых),
                         калории calories, средний пульс avg_heart_rate,
                         интенсивность intensity (высокая, средняя, низкая).

    Нужно решить три последовательные задачи, каждая использует результаты
    предыдущей:
        Задача 1 — загрузить данные и рассчитать общую статистику;
        Задача 2 — ТОП-3 активных пользователей, распределение по типам
                   тренировок, детальный анализ по имени пользователя;
        Задача 3 — построить четыре диаграммы.

    Требуемые функции:
        load_users_data(), load_workouts_data(), get_stats(users, workouts),
        analyze_user_activity(users), analyze_workout_types(workouts),
        find_user_workouts(users, user_name), analyze_user(user, workouts).

Запуск:
    python fitness.py
    python fitness.py data/users.xml data/workouts.xml
    python fitness.py data/users.xml data/workouts.xml Борис
"""

import os
import sys
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")           # сохранение диаграмм в файлы без окна
import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_USERS = os.path.join(BASE_DIR, "data", "users.xml")
DEFAULT_WORKOUTS = os.path.join(BASE_DIR, "data", "workouts.xml")
CHARTS_DIR = os.path.join(BASE_DIR, "charts")

TOTAL_SEPARATOR = "=" * 27          # линия под заголовком общей статистики
USER_SEPARATOR = "=" * 43           # линия под заголовком детального анализа

INT_FIELDS = ("user_id", "age", "weight")
WORKOUT_INT_FIELDS = ("workout_id", "user_id", "duration", "calories",
                      "avg_heart_rate")
WORKOUT_FLOAT_FIELDS = ("distance",)

TYPE_COLORS = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B3"]


# --------------------------------------------------------------------------
# Задача 1. Загрузка данных и общая статистика
# --------------------------------------------------------------------------

def _read_element(element, int_fields=(), float_fields=()):
    """Прочитать дочерние теги элемента в словарь с приведением типов."""
    record = {}

    for child in element:
        text = (child.text or "").strip()
        if child.tag in int_fields:
            record[child.tag] = int(text)
        elif child.tag in float_fields:
            record[child.tag] = float(text)
        else:
            record[child.tag] = text

    return record


def load_users_data(path=DEFAULT_USERS):
    """Загрузить пользователей из XML.

    Возвращает список словарей с полями user_id, name, age, weight,
    fitness_level. Пустой список, если файл не найден.
    """
    try:
        tree = ET.parse(path)
    except FileNotFoundError:
        print("Файл не найден: " + path)
        return []
    except ET.ParseError as error:
        print("Ошибка в XML-файле {0}: {1}".format(path, error))
        return []

    return [_read_element(user, INT_FIELDS) for user in tree.getroot().findall("user")]


def load_workouts_data(path=DEFAULT_WORKOUTS):
    """Загрузить тренировки из XML.

    Возвращает список словарей с полями workout_id, user_id, date, type,
    duration, distance, calories, avg_heart_rate, intensity.
    """
    try:
        tree = ET.parse(path)
    except FileNotFoundError:
        print("Файл не найден: " + path)
        return []
    except ET.ParseError as error:
        print("Ошибка в XML-файле {0}: {1}".format(path, error))
        return []

    return [
        _read_element(workout, WORKOUT_INT_FIELDS, WORKOUT_FLOAT_FIELDS)
        for workout in tree.getroot().findall("workout")
    ]


def total_minutes(workouts):
    """Суммарная продолжительность тренировок в минутах."""
    return sum(workout["duration"] for workout in workouts)


def total_distance(workouts):
    """Суммарная дистанция тренировок в километрах."""
    return sum(workout["distance"] for workout in workouts)


def get_stats(users, workouts):
    """Задача 1. Общая статистика по всем тренировкам."""
    print("ОБЩАЯ СТАТИСТИКА")
    print(TOTAL_SEPARATOR)
    print("Всего тренировок: {0}".format(len(workouts)))
    print("Всего пользователей: {0}".format(len(users)))
    print("Сожжено калорий: {0}".format(sum(w["calories"] for w in workouts)))
    print("Общее время: {0:.1f} часов".format(total_minutes(workouts) / 60))
    print("Пройдено дистанции: {0:.1f} км".format(total_distance(workouts)))

    return {
        "workouts": len(workouts),
        "users": len(users),
        "calories": sum(w["calories"] for w in workouts),
        "hours": total_minutes(workouts) / 60,
        "distance": total_distance(workouts),
    }


# --------------------------------------------------------------------------
# Задача 2. Анализ активности
# --------------------------------------------------------------------------

def group_by_user(users, workouts):
    """Разложить тренировки по пользователям: словарь «user_id -> список»."""
    grouped = {user["user_id"]: [] for user in users}

    for workout in workouts:
        # Тренировка неизвестного пользователя не должна ломать отчёт
        grouped.setdefault(workout["user_id"], []).append(workout)

    return grouped


def analyze_user_activity(users, workouts=None):
    """ТОП-3 самых активных пользователей.

    Для каждого пользователя считаются количество тренировок, суммарные
    калории и суммарное время в часах. Пользователи без тренировок тоже
    участвуют (с нулевыми показателями), но в ТОП-3, как правило, не попадают.

    Возвращает список словарей, отсортированный по убыванию активности.
    """
    if workouts is None:
        workouts = []

    grouped = group_by_user(users, workouts)

    activities = []
    for user in users:
        user_workouts = grouped.get(user["user_id"], [])
        activities.append({
            "name": user["name"],
            "fitness_level": user["fitness_level"],
            "workouts": len(user_workouts),
            "calories": sum(w["calories"] for w in user_workouts),
            "hours": total_minutes(user_workouts) / 60,
        })

    # Сортировка: сначала по числу тренировок, затем по калориям
    activities.sort(key=lambda item: (-item["workouts"], -item["calories"]))

    print("ТОП-3 АКТИВНЫХ ПОЛЬЗОВАТЕЛЕЙ:")
    for place, activity in enumerate(activities[:3], start=1):
        print("  {0}. {1} ({2}):".format(
            place, activity["name"], activity["fitness_level"]))
        print("   Тренировок: {0}".format(activity["workouts"]))
        print("   Калорий: {0}".format(activity["calories"]))
        print("   Время: {0:.1f} часов".format(activity["hours"]))
        if place < 3:
            print()

    return activities


def analyze_workout_types(workouts):
    """Распределение тренировок по типам.

    Типы выводятся в порядке первого появления в файле данных.
    Возвращает словарь «тип -> статистика».
    """
    stats = {}

    for workout in workouts:
        kind = workout["type"]
        entry = stats.setdefault(kind, {
            "count": 0,
            "duration": 0,
            "calories": 0,
            "distance": 0.0,
        })
        entry["count"] += 1
        entry["duration"] += workout["duration"]
        entry["calories"] += workout["calories"]
        entry["distance"] += workout["distance"]

    total = len(workouts)
    print("РАСПРЕДЕЛЕНИЕ ПО ТИПАМ ТРЕНИРОВОК:")
    for kind, entry in stats.items():
        count = entry["count"]
        percent = count / total * 100 if total else 0.0
        print("  {0}: {1} тренировок ({2:.1f}%)".format(
            kind.capitalize(), count, percent))
        print("    Средняя длительность: {0} мин".format(
            round(entry["duration"] / count)))
        print("    Средние калории: {0} ккал".format(
            round(entry["calories"] / count)))

    return stats


def find_user_workouts(users, user_name, workouts=None):
    """Найти все тренировки пользователя по имени (регистр не важен).

    Возвращает список тренировок; пустой список, если пользователь
    не найден или у него нет тренировок.
    """
    if workouts is None:
        workouts = []

    user = next((item for item in users
                 if item["name"].lower() == user_name.lower()), None)
    if user is None:
        return []

    return [workout for workout in workouts if workout["user_id"] == user["user_id"]]


def favorite_type(workouts):
    """Самый частый тип тренировок; при равенстве — первый встреченный."""
    counts = {}
    for workout in workouts:
        counts[workout["type"]] = counts.get(workout["type"], 0) + 1

    if not counts:
        return None
    return max(counts.items(), key=lambda item: item[1])[0]


def analyze_user(user, workouts):
    """Детальный анализ тренировок пользователя."""
    print("ДЕТАЛЬНЫЙ АНАЛИЗ ДЛЯ ПОЛЬЗОВАТЕЛЯ: {0}".format(user["name"]))
    print(USER_SEPARATOR)
    print("Возраст: {0} лет, Вес: {1} кг".format(user["age"], user["weight"]))
    print("Уровень: {0}".format(user["fitness_level"]))
    print("Тренировок: {0}".format(len(workouts)))
    print("Сожжено калорий: {0}".format(sum(w["calories"] for w in workouts)))
    print("Общее время: {0:.1f} часов".format(total_minutes(workouts) / 60))
    print("Пройдено дистанции: {0:.1f} км".format(total_distance(workouts)))

    if workouts:
        print("Средние калории за тренировку: {0}".format(
            round(sum(w["calories"] for w in workouts) / len(workouts))))
        print("Любимый тип тренировки: {0}".format(favorite_type(workouts)))
    else:
        print("Средние калории за тренировку: 0")
        print("Любимый тип тренировки: нет данных")


# --------------------------------------------------------------------------
# Задача 3. Визуализация
# --------------------------------------------------------------------------

def save_figure(figure, file_name):
    """Сохранить диаграмму в папку charts и вернуть путь к файлу."""
    if not os.path.isdir(CHARTS_DIR):
        os.makedirs(CHARTS_DIR)

    path = os.path.join(CHARTS_DIR, file_name)
    figure.tight_layout()
    figure.savefig(path, dpi=150)
    plt.close(figure)
    return path


def plot_workout_types(type_stats):
    """Круговая диаграмма типов тренировок."""
    labels = [kind.capitalize() for kind in type_stats]
    sizes = [entry["count"] for entry in type_stats.values()]

    figure, axes = plt.subplots(figsize=(7, 6))
    wedges, texts, autotexts = axes.pie(
        sizes,
        labels=labels,
        autopct="%1.1f%%",
        startangle=90,
        colors=TYPE_COLORS[:len(labels)],
        wedgeprops={"edgecolor": "white"},
    )
    for text in autotexts:
        text.set_fontsize(9)
    axes.set_title("Типы тренировок")
    axes.axis("equal")               # круг, а не эллипс

    return save_figure(figure, "workout_types_pie.png")


def plot_user_activity(activities):
    """Столбчатая диаграмма активности пользователей."""
    names = [item["name"] for item in activities]
    counts = [item["workouts"] for item in activities]

    figure, axes = plt.subplots(figsize=(9, 5))
    bars = axes.bar(names, counts, color="#4C72B0")
    axes.bar_label(bars)
    axes.set_title("Количество тренировок по пользователям")
    axes.set_xlabel("Пользователь")
    axes.set_ylabel("Тренировок")
    axes.grid(axis="y", alpha=0.3)
    axes.set_axisbelow(True)

    return save_figure(figure, "user_activity_bar.png")


def plot_workout_efficiency(type_stats):
    """Столбчатая диаграмма эффективности тренировок.

    Эффективность — среднее количество калорий, сожжённых за одну минуту
    тренировки данного типа.
    """
    labels = [kind.capitalize() for kind in type_stats]
    efficiency = [
        entry["calories"] / entry["duration"] if entry["duration"] else 0.0
        for entry in type_stats.values()
    ]

    figure, axes = plt.subplots(figsize=(9, 5))
    bars = axes.bar(labels, efficiency, color="#55A868")
    axes.bar_label(bars, fmt="%.2f")
    axes.set_title("Эффективность тренировок (ккал/мин)")
    axes.set_xlabel("Тип тренировки")
    axes.set_ylabel("Калорий за минуту")
    axes.grid(axis="y", alpha=0.3)
    axes.set_axisbelow(True)
    axes.tick_params(axis="x", rotation=15)

    return save_figure(figure, "workout_efficiency_bar.png")


def plot_users_comparison(activities):
    """Сравнительная диаграмма пользователей: калории и время в часах."""
    names = [item["name"] for item in activities]
    calories = [item["calories"] for item in activities]
    hours = [round(item["hours"], 1) for item in activities]

    positions = list(range(len(names)))
    offset = 0.4

    figure, axes = plt.subplots(figsize=(10, 5))
    left = axes.bar([p - offset / 2 for p in positions], calories,
                    width=offset, label="Калории", color="#C44E52")
    right = axes.bar([p + offset / 2 for p in positions], hours,
                     width=offset, label="Время, ч", color="#4C72B0")

    axes.bar_label(left, fontsize=8)
    axes.bar_label(right, fontsize=8)
    axes.set_xticks(positions)
    axes.set_xticklabels(names, rotation=20)
    axes.set_title("Сравнение пользователей: калории и время тренировок")
    axes.set_ylabel("Значение")
    axes.legend()
    axes.grid(axis="y", alpha=0.3)
    axes.set_axisbelow(True)

    return save_figure(figure, "users_comparison.png")


# --------------------------------------------------------------------------
# Точка входа
# --------------------------------------------------------------------------

def main():
    users_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_USERS
    workouts_path = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_WORKOUTS
    target_name = sys.argv[3] if len(sys.argv) > 3 else "Борис"

    users = load_users_data(users_path)
    workouts = load_workouts_data(workouts_path)

    if not users or not workouts:
        print("Нет данных для анализа.")
        return

    # Задача 1
    get_stats(users, workouts)
    print()

    # Задача 2
    activities = analyze_user_activity(users, workouts)
    print()
    type_stats = analyze_workout_types(workouts)
    print()

    user = next((item for item in users
                 if item["name"].lower() == target_name.lower()), None)
    if user is None:
        print("Пользователь не найден: " + target_name)
    else:
        analyze_user(user, find_user_workouts(users, user["name"], workouts))
    print()

    # Задача 3
    charts = [
        plot_workout_types(type_stats),
        plot_user_activity(activities),
        plot_workout_efficiency(type_stats),
        plot_users_comparison(activities),
    ]
    print("Диаграммы сохранены в папке charts:")
    for chart in charts:
        print("  " + os.path.basename(chart))


if __name__ == "__main__":
    main()