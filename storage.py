# storage.py
# save/load the student to a text file
#
# file looks like this:
#   STUDENT|Sample Student
#   SEMESTER|Fall 2026
#   COURSE|COP 1500 Intro to CS|3|A

from errors import SaveFileErr, GPAError
from models import Student, Course

SEP = "|"
DEFAULT_FILENAME = "gpa_data.txt"


def student_to_lines(student):
    lines = ["STUDENT" + SEP + student.name]
    for semester in student.semesters:
        lines.append("SEMESTER" + SEP + semester.term_name)
        for course in semester.courses:
            name, credits, letter = course.to_record()
            name = name.replace(SEP, "/")   # a | in the name would break the file
            lines.append(SEP.join(["COURSE", name, str(credits), letter]))
    return lines


def save_student(student, filename=DEFAULT_FILENAME):
    lines = student_to_lines(student)
    with open(filename, "w", encoding="utf-8") as f:
        for line in lines:
            f.write(line + "\n")
    return len(lines)


def load_student(filename=DEFAULT_FILENAME):
    # returns (student, warnings). bad lines get skipped instead of crashing
    with open(filename, "r", encoding="utf-8") as f:
        lines = f.readlines()

    student = None
    semester = None
    warnings = []
    line_num = 0

    for raw in lines:
        line_num += 1
        line = raw.strip()
        if line == "" or line.startswith("#"):
            continue

        parts = line.split(SEP)
        tag = parts[0].upper()

        try:
            if tag == "STUDENT":
                student = Student(parts[1])
            elif tag == "SEMESTER":
                if student is None:
                    raise SaveFileErr("SEMESTER came before STUDENT")
                semester = student.add_semester(parts[1])
            elif tag == "COURSE":
                if semester is None:
                    raise SaveFileErr("COURSE came before any SEMESTER")
                if len(parts) != 4:
                    raise SaveFileErr("COURSE line needs 4 parts")
                semester.add_course(Course(parts[1], parts[2], parts[3]))
            else:
                raise SaveFileErr(f"don't know what '{tag}' is")
        except (GPAError, ValueError, IndexError) as e:
            warnings.append(f"skipped line {line_num} ({e})")

    if student is None:
        raise SaveFileErr("no STUDENT line in that file, it's not a save file")
    return student, warnings
