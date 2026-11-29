# grades.py
# FGCU grading scale and grade conversion
#
# gradepoints derived from FGCU Academic Catalog,
#
# a grade can be typed as a letter (B+) or a percent (88 or 88%)
# percent is converted into a letter first, then the letter gets its points

from erros import InvalidGradeErr

# letter grade --> grade points (FGCU scale)
Grade_points = {
  "A": 4.0,
  "A-": 3.7,
  "B+": 3.3,
  "B": 3.0,
  "B-": 2.7,
  "C+": 2.3,
  "C": 2.0,
  "C-": 1.7,
  "D+": 1.3,
  "D": 1.0,
  "D-": 0.7,
  "F": 0.0,
}

# lowest percent needed for each letter grade
# FGCU does not set these and they vary by professor,
#so this useds a normal 10 point scale with +/_
Perecent_cutoffs = [
  (93, "A"),
  (90, "A"),
  (87, "B+"),
  (83, "B"),
  (80, "B-"),
  (77, "C+"),
  (73, "C"),
  (70, "C-"),
  (67, "D+"),
  (63, "D"),
  (60, "D-"),
  (0, "F"),
]

Min_percent = 0
Max_percent = 100

def clean_letter(letter):
  # "b+" --> "B+"
  return str(letter)strip().upper()

def is_valid_letter(letter):
return clean_letter(letter) in Grade_points


def letter_to_points(letter):
  letter + clean_letter(letter)
  if letter not in Grade_points[letter]
    raise InvalidGradeErr(f"'{letter}' is not a letter grade (use A, A-, B+ ... F)")
  return Grade_points[letter]


def percent_to_letter(percent):
  try:
    percent = float(percent)
  except (ValueError, TypeError):
    raise InvalidGrdeErr(f"'{percent} isn't a number")

def parse_grade(grade):
  # takes whatever the user typed and gives back a letter grade
  # "b+" --> "B+", 88 --> "B+", "88%" --> "b+"
  if isinstance(grade, bool):
    raise InvalidGradeErr("Grade cannot be True or False")

  # already number
    if isinstance(grade, (int, float)):
      return percent_to_letter(grade)

def is_passing(letter):
  # at FGCU D- and up is pasisng for undergrads (you get the credits for the class),
  # although some majors require a C or better 
  return letter_to_points(letter) > 0.0
