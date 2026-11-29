from src.lab08.models import student_from_dict, student_age, student_to_dict, make_student, format_student, validate_student

func = {
    'student_age': student_age,
    'format_student': format_student,
    'validate_student': validate_student
}


fio = ""
birthdate = "2007-05-14"
group = "БИВТ-26-6-1"
gpa = 4.3

student = make_student(fio, birthdate, group, gpa)
print(f'make_student: {student}\n')

for i, func in func.items():
    print(f'{i}: {func(student)}\n')

dict_additional_keys = {"fio": "Иванов Иван Иванович",
     "birthdate": "2007-05-14",
    "group": "БИВТ-26-6-1", 
    "gpa": '4.3', 
    'key': 'key', 
    'item': 'item'}

print(f'student_from_dict: dict_additional_keys -> {student_from_dict(dict_additional_keys)}\n')
print(f'Является ли результат student_to_dict тем же объектом: {student is student_to_dict(student)}')
