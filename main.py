# GPA Calculator
# COP 1500 group project - Colin Pearson & Sophia Ariza
# run: python main.py

from errors import GPAError, SaveFileErr
from models import Student, Course, Max_creds
from grades import parse_grade, points_to_letter, scale_table
from storage import save_student, load_student, DEFAULT_FILENAME

WIDTH = 64


# ---------- input (keeps asking until the input is valid) ----------

def get_text(prompt, allow_blank=False):
    while True:
        answer = input(prompt).strip()
        if answer != "" or allow_blank:
            return answer
        print("  type something")


def get_int(prompt, low, high):
    while True:
        answer = input(prompt).strip()
        try:
            num = int(answer)
        except ValueError:
            print(f"  '{answer}' isn't a whole number")
            continue
        if low <= num <= high:
            return num
        print(f"  has to be from {low} to {high}")


def get_yes_no(prompt):
    while True:
        answer = input(prompt + " (y/n): ").strip().lower()
        if answer == "y" or answer == "yes":
            return True
        if answer == "n" or answer == "no":
            return False
        print("  y or n")


def get_grade(prompt):
    while True:
        try:
            return parse_grade(input(prompt))
        except GPAError as e:
            print("  " + str(e))


def choose_from_list(items, label):
    # numbered list, returns the item or None if they cancel
    if len(items) == 0:
        print(f"  no {label}s yet")
        return None

    print(f"\nPick a {label}:")
    for i in range(len(items)):
        print(f"  {i + 1}. {items[i]}")
    print("  0. Cancel")

    choice = get_int("> ", 0, len(items))
    if choice == 0:
        return None
    return items[choice - 1]


def pause():
    input("\n(press Enter)")


# ---------- printing ----------

def divider(char="-"):
    print(char * WIDTH)


def print_title(text):
    print()
    divider("=")
    print(text.center(WIDTH))
    divider("=")


def format_gpa(gpa):
    if gpa is None:
        return "N/A"
    return f"{gpa:.2f}"


def print_semester(semester):
    print("\n" + semester.term_name)
    divider()
    if len(semester.courses) == 0:
        print("  (no courses yet)")
        return

    print(f"  {'#':<3}{'Course':<36}{'Credits':>8}{'Grade':>7}{'Points':>8}")
    num = 1
    for course in semester.courses:
        print(f"  {num:<3}{course.name[:35]:<36}{course.credits:>8}{course.letter:>7}"
              f"{course.quality_points():>8.1f}")
        num += 1
    divider()
    gpa = semester.gpa()
    print(f"  Semester GPA: {format_gpa(gpa)} ({points_to_letter(gpa)})    "
          f"Credits earned: {semester.earned_credits()}/{semester.total_credits()}")


# ---------- menu options ----------

def add_semester(student):
    print_title("Add Semester")
    name = get_text("Semester name (ex. Fall 2026): ")
    student.add_semester(name)
    print("Added " + name)


def add_courses(student):
    print_title("Add Courses")
    if len(student.semesters) == 0:
        print("You need a semester first.")
        add_semester(student)

    semester = choose_from_list(student.semesters, "semester")
    if semester is None:
        return

    another = True
    while another:
        name = get_text("\nCourse name: ")
        credits = get_int(f"Credits (1-{Max_creds}): ", 1, Max_creds)
        letter = get_grade("Grade (letter like B+ or percent like 88): ")
        try:
            course = Course(name, credits, letter)
            semester.add_course(course)
            print("Added " + str(course))
        except GPAError as e:
            print("Couldn't add it: " + str(e))
        another = get_yes_no("Add another?")


def edit_grade(student):
    print_title("Edit Grade")
    semester = choose_from_list(student.semesters, "semester")
    if semester is None:
        return
    course = choose_from_list(semester.courses, "course")
    if course is None:
        return

    old = course.letter
    course.set_grade(get_grade(f"New grade (currently {old}): "))
    print(f"{course.name}: {old} -> {course.letter}")


def remove_item(student):
    print_title("Remove")
    print("1. Remove a course")
    print("2. Remove a whole semester")
    print("0. Cancel")
    choice = get_int("> ", 0, 2)
    if choice == 0:
        return

    semester = choose_from_list(student.semesters, "semester")
    if semester is None:
        return

    if choice == 1:
        course = choose_from_list(semester.courses, "course")
        if course is not None and get_yes_no("Remove " + course.name + "?"):
            semester.remove_course(course.name)
            print("Removed.")
    else:
        if get_yes_no(f"Remove {semester.term_name} and all its courses?"):
            student.remove_semester(semester.term_name)
            print("Removed.")


def view_transcript(student):
    print_title("Transcript - " + student.name)
    if len(student.semesters) == 0:
        print("No semesters yet, add one from the menu.")
        return
    for semester in student.semesters:
        print_semester(semester)

    gpa = student.cumulative_gpa()
    print()
    divider("=")
    print(f"  Cumulative GPA:       {format_gpa(gpa)} ({points_to_letter(gpa)})")
    print(f"  Credits:              {student.total_credits()}")
    print(f"  Credits earned:       {student.earned_credits()}")
    print(f"  Quality points:       {student.quality_points():.1f}")
    print(f"  Standing:             {student.standing()}")
    divider("=")


def what_if(student):
    print_title("What If")
    print("Enter classes you're planning to take and the grade you think you'll get.")
    planned = []   # list of (credits, letter) tuples

    while True:
        credits = get_int(f"\nCredits for class {len(planned) + 1} (0 when done): ", 0, Max_creds)
        if credits == 0:
            break
        letter = get_grade("Expected grade: ")
        planned.append((credits, letter))

    if len(planned) == 0:
        print("Nothing entered.")
        return

    current = student.cumulative_gpa()
    new = student.what_if_gpa(planned)
    print("\nCurrent GPA: " + format_gpa(current))
    print("New GPA:     " + format_gpa(new))
    if current is not None:
        print(f"Change:      {new - current:+.2f}")


def show_scale(student):
    print_title("FGCU Grading Scale")
    print(scale_table())
    print("\nPoints are from the FGCU catalog. Percent cutoffs are the standard ones,")
    print("your professor's syllabus might be a little different.")


def save(student):
    filename = get_text(f"Filename (Enter = {DEFAULT_FILENAME}): ", allow_blank=True)
    if filename == "":
        filename = DEFAULT_FILENAME
    try:
        count = save_student(student, filename)
        print(f"Saved {count} lines to {filename}")
    except OSError as e:
        print("Couldn't save: " + str(e))


def load(student):
    # loading replaces the current student so this one returns it
    filename = get_text(f"Filename (Enter = {DEFAULT_FILENAME}): ", allow_blank=True)
    if filename == "":
        filename = DEFAULT_FILENAME
    try:
        loaded, warnings = load_student(filename)
    except FileNotFoundError:
        print(f"Can't find {filename}")
        return student
    except SaveFileErr as e:
        print("Couldn't load: " + str(e))
        return student
    else:
        for w in warnings:
            print("  warning: " + w)
        print(f"Loaded {loaded.name} - {len(loaded.semesters)} semesters, {len(loaded.all_courses())} courses")
        return loaded


# ---------- main menu ----------

# menu number -> (text, function)
MENU = {
    1: ("Add a semester", add_semester),
    2: ("Add courses", add_courses),
    3: ("Edit a grade", edit_grade),
    4: ("Remove a course or semester", remove_item),
    5: ("View transcript / GPA", view_transcript),
    6: ("What if calculator", what_if),
    7: ("Grading scale", show_scale),
    8: ("Save", save),
    9: ("Load", load),
}

# these options don't change anything
READ_ONLY = {5, 6, 7, 8}


def print_menu(student):
    print_title("GPA Calculator")
    print(f"Student: {student.name}    GPA: {format_gpa(student.cumulative_gpa())}\n")
    for num, (text, func) in MENU.items():
        print(f"  {num}. {text}")
    print("  0. Quit")


def main():
    print_title("GPA Calculator")
    student = Student(get_text("Your name (or Enter to skip): ", allow_blank=True))
    unsaved = False

    running = True
    while running:
        print_menu(student)
        choice = get_int("\n> ", 0, len(MENU))

        if choice == 0:
            if unsaved and get_yes_no("You have unsaved changes, save first?"):
                save(student)
            running = False
            continue

        text, func = MENU[choice]
        try:
            if choice == 9:
                student = func(student)
                unsaved = False
            else:
                func(student)
                if choice == 8:
                    unsaved = False
                elif choice not in READ_ONLY:
                    unsaved = True
        except GPAError as e:
            print("\nError: " + str(e))
        except ValueError as e:
            print("\nInvalid input: " + str(e))
        finally:
            pause()

    print("\nBye!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nClosed.")
