# Лабораторная работа №8

## Модуль ```models.py```

Для ```student_age``` проверяем, был ли в этом году у человека день рождения, если нет, вычитаем 1 год из разности today.year - birth.year


```python
STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")
from datetime import date

def make_student(fio, birthdate, group, gpa) -> dict:
    
    if not isinstance(fio, str) or not fio.strip():
        raise ValueError(f"fio должно быть непустой строкой, отличной от пробелов, получено {fio}")
    
    if not isinstance(group, str) or not group.strip():
        raise ValueError(f"group должно быть непустой строкой, отличной от пробелов, получено {group}")
    
    if not isinstance(gpa, (int, float)):
        raise TypeError(f"gpa должно быть int или float, получено {gpa} : {type(gpa)}")
    
    gpa_float = float(gpa)
    
    if not (0 <= gpa_float <= 5):
        raise ValueError(f"gpa: {gpa_float!r} вне диапазона [0,5]")
    
    try:
        d = date.fromisoformat(birthdate)
    except (TypeError, ValueError):
        raise ValueError(f"birthdate : {birthdate!r} - невалидная дата в формате YYYY-MM-DD")

    if d > date.today():
        raise ValueError(f"Студента с такой датой рождения не существует : {birthdate}")
    
    return {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa_float}

def validate_student(rec) -> None:
    
    if not isinstance(rec, dict):
        raise ValueError(f"В функцию передан не словарь: {rec!r}")
    
    if set(rec) != set(STUDENT_FIELDS):
        raise ValueError(f"Несоотвествие полей: {set(rec)} не подходит под {set(STUDENT_FIELDS)}")
    
    fio, birthdate, group, gpa = (rec[field] for field in STUDENT_FIELDS)
    
    if not isinstance(group, str) or not group.strip():
        raise ValueError(f"group должно быть непустой строкой, отличной от пробелов, получено {group}")
    
    if not isinstance(gpa, (int, float)):
        raise TypeError(f"gpa должно быть int или float, получено {gpa} : {type(gpa)}")
    
    gpa_float = float(gpa)
    
    if not (0 <= gpa_float <= 5):
        raise ValueError(f"gpa: {gpa_float!r} вне диапазона [0,5]")
    
    try:
        d = date.fromisoformat(birthdate)
    except (TypeError, ValueError):
        raise ValueError(f"birthdate : {birthdate!r} - невалидная дата в формате YYYY-MM-DD")

def student_age(rec, today=None) -> int:
    '''today в формате YYYY-MM-DD'''
    
    if today is None:
        today = date.today()
    
    birth = date.fromisoformat(rec["birthdate"])
    
    if birth > today:
        raise ValueError(f"birthdate: {birth} — позже даты {today}")

    age = today.year - birth.year - ((birth.month, birth.day) > (today.month, today.day))
    
    return age

def format_student(rec) -> str:
    '''Красивый вывод: Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30'''
    fio, birthdate, group, gpa = (rec[field] for field in STUDENT_FIELDS)
    age = student_age(rec)
    fam, name, otch = [i for i in fio.split()]
    initials = f'{fam} {name[0]}.{otch[0]}.'
    s = f"{initials} ({group}), {age}, GPA {gpa}"
    return s

def student_to_dict(rec) -> dict:
    """Копия записи для сериализации (не тот же объект)."""
    return {field: rec[field] for field in STUDENT_FIELDS}

def student_from_dict(d) -> dict:
    if not isinstance(d, dict):
        raise ValueError("Функция student_from_dict требует на вход словарь")
    missing = [field for field in STUDENT_FIELDS if field not in d]
    if missing:
        raise ValueError(f"Недостающие ключи: {missing}")
    rec = {field: d[field] for field in STUDENT_FIELDS}
    gpa = rec["gpa"]
    if not isinstance(gpa, bool):
        try:
            gpa_fl = float(gpa)
        except ValueError:
            raise ValueError(f"В поле gpa невалидное значение: {gpa}, {type(gpa)}")
    if gpa_fl != gpa_fl or gpa_fl in (float("inf"), float("-inf")):
        raise ValueError(f"gpa: {gpa!r} — не конечное число")
    rec["gpa"] = gpa_fl
    validate_student(rec)
    return rec
```
## Модуль ```serialize.pu```

В функции ```students_from_json``` релизована политика **skip** и **strict** по выбору.

```python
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
            print(f"Запись {i}: {reason}")
    return students
```




## Проверка модуля ```models.py```

[Скрипт для прооверки работы](tests.py)

![Вывод работы скрипта](../../images/lab08/tests.png)

Примеры работы с невалидными данными:

![alt text](../../images/lab08/wrong_date.png)

![alt text](../../images/lab08/wrong_gpa.png)

![alt text](../../images/lab08/wrong_string.png)


## Модуль ```serialize.py```

[Скрипт для теста модуля](json_tests.py)

Скрипт создает список записей из файла ```students_input.json``` и записывает её в файл ```students_output.json```

Файл ```students_input.json```:

```json
[
  {"fio": "Иванов Иван Иванович", "birthdate": "2007-05-14", "group": "БИВТ-26-6-1", "gpa": 4.3},
  {"fio": "Петров Петр Петрович", "birthdate": "2003-02-28", "group": "БИВТ-26-6-2", "gpa": 4.9},
  {"fio": "Сидорова Анна Анатольевна", "birthdate": "2036-11-02", "group": "БИВТ-26-6-1", "gpa": "5.0"}
]
```

Результат работы скрипта: ```students_output.json```

![students_output](../../images/lab08/students_output.png)

При попытке десериализации из ```students_bad.json``` со значением policy='strict'(стоит по умолчанию) программа падает с ошибкой, понятной пользователю

![alt text](../../images/lab08/gpa_7.png)

При policy='skip' в терминал выводятся индексы пропущенных записей и причина их пропуска.

![skip_policy](../../images/lab08/skip_policy.png)