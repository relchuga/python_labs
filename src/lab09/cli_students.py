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
