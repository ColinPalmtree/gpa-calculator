# grades.py
# FGCU grading scale and grade conversion
#
# gradepoints derived from FGCU Academic Catalog,
#
# a grade can be typed as a letter (B+) or a percent (88 or 88%)
# percent is converted into a letter first, then the letter gets its points

from errors import InvalidGradeErr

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
#so this uses a normal 10 point scale with +/-
Percent_cutoffs = [
  (93, "A"),
  (90, "A-"),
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
  return str(letter).strip().upper()

def is_valid_letter(letter):
  return clean_letter(letter) in Grade_points


def letter_to_points(letter):
  letter = clean_letter(letter)
  if letter not in Grade_points:
    raise InvalidGradeErr(f"'{letter}' is not a letter grade (use A, A-, B+ ... F)")
  return Grade_points[letter]


def percent_to_letter(percent):
  try:
    percent = float(percent)
  except (ValueError, TypeError):
    raise InvalidGradeErr(f"'{percent}' isn't a number")
  if percent < Min_percent or percent > Max_percent:
    raise InvalidGradeErr(f"percent has to be {Min_percent}-{Max_percent} (you put {percent:g})")
  for cutoff, letter in Percent_cutoffs:
    if percent >= cutoff:
      return letter
  return "F" # shouldn't get here considering cutoff is 0

def parse_grade(grade):
  # takes whatever the user typed and gives back a letter grade
  # "b+" --> "B+", 88 --> "B+", "88%" --> "B+"
  if isinstance(grade, bool):
    raise InvalidGradeErr("Grade cannot be True or False")

  # already number
  if isinstance(grade, (int, float)):
      return percent_to_letter(grade)
    
  text = clean_letter(grade)
  if text == "":
    raise InvalidGradeErr ("Grade can't be blank")

  #letter grade 
  if text in Grade_points:
    return text

  # percent typed as text like "88" and "88%"
  number = text.rstrip("%").strip()
  try:
    float(number)
  except ValueError:
    raise InvalidGradeErr(f"'{grade}' isn't a grade (use a letter like B+ or a percent like 88)")
  return percent_to_letter(number)

def is_passing(letter):
  # at FGCU D- and up is passing for undergrads (you get the credits for the class),
  # although some majors require a C or better 
  return letter_to_points(letter) > 0.0


def points_to_letter(gpa):
  # turns a GPA back into a letter, like 3.4 --> "B+" (used on the transcript)
  if gpa is None:
    return "N/A"
  for letter, points in Grade_points.items():
    if gpa >= points:
      return letter
  return "F"


def scale_table():
  # the grading scale as a lined up table for menu option 7
  lines = [f"{'Letter':<8}{'Min %':<8}{'Points':<8}"]
  for cutoff, letter in Percent_cutoffs:
    lines.append(f"{letter:<8}{cutoff:<8}{Grade_points[letter]:<8.1f}")
  return "\n".join(lines)
