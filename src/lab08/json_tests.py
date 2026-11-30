from src.lab08.models import student_from_dict, student_age, student_to_dict, make_student, format_student, validate_student
from src.lab08.serialize import students_to_json, students_from_json

student_input = students_from_json('data/lab08/students_input.json')

students_to_json(student_input, 'data/lab08/students_output.json')

students_bad = students_from_json('data/lab08/students_bad.json', policy='skip')