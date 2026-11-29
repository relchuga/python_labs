import json

from src.lab08.models import validate_student, STUDENT_FIELDS, student_from_dict


def students_to_json(students, path):
    """Сохраняет список записей студентов в JSON-файл."""
    for i, rec in enumerate(students):
        try:
            validate_student(rec)
        except ValueError as e:
            raise ValueError(f"students[{i}]: {e}") from e

    with open(path, "w", encoding="utf-8") as f:
        json.dump(students, f, ensure_ascii=False, indent=2)

def students_from_json(path, *, policy='strict') -> list[dict]:
    if policy not in ('strict', 'skip'):
        raise ValueError(f"policy: {policy!r}, ожидается 'strict' или 'skip'")
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError(f"Ожидается json-массив, получено {type(data).__name__}")
    students = []
    skipped = []
    for i, item in enumerate(data):
        try:
            students.append(student_from_dict(item))
        except ValueError as e:
            if policy == 'strict':
                raise ValueError(f"{path}: запись [{i}]: {e}") from e
            skipped.append((i,str(e)))
    if skipped:
        print(f"Пропущено записей: {len(skipped)}")
        for i, reason in skipped:
            print(f"{i}: {reason}")
    return students

students = students_from_json('data/students.json', policy='skip')
print(students)
