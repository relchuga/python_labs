# Лабораторная №9
## Модуль ```group.py```

```python
import csv
from pathlib import Path
from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student
from src.lib.text import normalize

HEADER = STUDENT_FIELDS


def ensure_storage(path):
    """Если файла нет — создаёт каталоги и файл со строкой-заголовком."""
    path = Path(path)
    if path.exists():
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerow(HEADER)

def load_students(path):
    """Читает CSV и возвращает список валидных записей.

    Битая строка — ValueError с номером строки и причиной.
    """
    ensure_storage(path)

    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            return []
        if list(reader.fieldnames) != list(HEADER):
            raise ValueError(f"{path}: заголовок {reader.fieldnames} — ожидался {list(HEADER)}")

        rows = []
        for row in reader:
            if None in row:
                raise ValueError(f"{path}: лишние колонки {row[None]}")
            rows.append(student_from_dict(row))

    return rows



def save_students(path: str | Path, students: list[dict]) -> None:
    path = Path(path)
    ensure_storage(path)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(students)

def list_students(path, sort_by=None):
    """Возвращает список студентов, остортированный по sort_by"""
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError(f"sort_by: {sort_by} - ожидается None, 'fio', 'gpa'")
    students = load_students(path)
    if sort_by is None:
        return students
    students_sorted = sorted(students, key = lambda s: s[sort_by])
    return students_sorted



def add_student(path, student):
    """Добавляет в конец запись о студенте"""
    path = Path(path)
    validate_student(student)
    data = load_students(path)
    data.append(student)
    save_students(path, data)



def find_students(path, substr):
    """Возвращает все записи в fio которых есть substr без учета регистра"""
    rows = load_students(path)
    return [r for r in rows if normalize(substr) in normalize(r["fio"])]


def remove_student(path, fio):
    """Удаляет все записи с переданным fio"""
    rows = load_students(path)
    remaining = [r for r in rows if r["fio"] != fio]
    deleted = len(rows) - len(remaining)
    if deleted:
        save_students(path, remaining)
    return deleted



def update_student(path, fio, **fields):
    diff = set(fields) - set(STUDENT_FIELDS)
    if diff:
        raise KeyError(f"неизвестные поля: {diff}, допустимые - {STUDENT_FIELDS}")
    rows = load_students(path)
    k = -1
    for i, row in enumerate(rows):
        if row["fio"] == fio:
            row.update(fields)
            k = i
            validate_student(row)
            break
    if k != -1:
        save_students(path, rows)
        return True
    return False
```
## Модуль ```cli_students.py```

```python
import argparse
import sys
from src.lab09.group import add_student, list_students, find_students, remove_student, update_student, load_students
from src.lab08.models import format_student

def main():
    parser = argparse.ArgumentParser(description="CLI‑утилиты лабораторной №8")
    parser.add_argument("--db", default="data/lab09/students.csv", help="Путь до файла")
    subparsers = parser.add_subparsers(dest="command")

    add_parser = subparsers.add_parser("add", help="Добавление записи")
    add_parser.add_argument("--fio", required=True, help="Фио строкой")
    add_parser.add_argument("--birthdate", required=True, help="Дата рождения строкой")
    add_parser.add_argument("--group", required=True, help="Группа строкой")
    add_parser.add_argument("--gpa", required=True, type = float, help="Средний балл строкой")

    list_parser = subparsers.add_parser("list", help="Вывести список студентов")
    list_parser.add_argument("--sort", choices=["fio", "gpa"], default=None, help="Поле для сортировки (fio или gpa)")

    find_parser = subparsers.add_parser("find", help="Найти студентов по подстроке в ФИО")
    find_parser.add_argument("--q", required=True, help="Подстрока для поиска")

    remove_parser = subparsers.add_parser("remove", help="Удалить студента по точному ФИО")
    remove_parser.add_argument("--fio", required=True, help="ФИО студента для удаления")

    update_parser = subparsers.add_parser("update", help="Обновить данные существующего студента")
    update_parser.add_argument("--fio", required=True, help="ФИО студента")
    update_parser.add_argument("--birthdate", help="Дата рождения (YYYY-MM-DD)")
    update_parser.add_argument("--group", help="Учебная группа")
    update_parser.add_argument("--gpa", type=float, help="Средний балл (0.0 - 5.0)")

    args = parser.parse_args()

    try:
        if args.command == "add":
            student_data = {"fio": args.fio, "birthdate": args.birthdate, "group": args.group, "gpa": args.gpa,}
            add_student(args.db, student_data)
            print(f"Студент '{args.fio}' добавлен.")
        elif args.command == "list":
            students = list_students(args.db, sort_by=args.sort)
            for s in students:
                print(format_student(s))
        elif args.command == 'find':
            students = find_students(args.db, args.q)
            for s in students:
                print(format_student(s))
        elif args.command == "remove":
            deleted_cnt = remove_student(args.db, args.fio)
            print(f"Удалено записей: {deleted_cnt}")
        elif args.command == "update":
            fields = {}

            if args.gpa is not None:
                fields["gpa"] = args.gpa

            if args.group is not None:
                fields["group"] = args.group

            if args.birthdate is not None:
                fields["birthdate"] = args.birthdate

            found = update_student(args.db, args.fio, **fields)
            if found:
                print("Запись обновлена")
            else:
                print(f"Студент {args.fio} не найден - файл не изменен")
    except (ValueError, KeyError) as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
```
## Примеры использования CLI

Испоьзование add, remove, update, list, find

![alt text](../../images/lab09/Add_remove.png)

![alt text](../../images/lab09/all_actions_done.png)

Попытка записи с gpa 7.0

![alt text](<../../images/lab09/wrong gpa.png)