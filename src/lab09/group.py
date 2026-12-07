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
