# Student Academic Management System

A local, menu-driven academic records application written with the Python
standard library. Students, subjects, marks, and attendance are persisted in
CSV files. No cloud services, database, external packages, or authentication
are used.

## Requirements and run

- Python 3.9 or newer (uses standard-library `dataclasses`-independent APIs).
- From the project root:

```text
python main.py
```

The program creates `data/` and its four CSV files the first time it runs.
Choose **11** to exit. To run the automated tests:

```text
python -m unittest discover -s tests -v
```

## Menu

1. Add a student
2. View all students
3. Search by student ID, name, or class/section
4. Update a student's name and/or class/section
5. Delete a student and linked marks/attendance
6. Add or list subjects
7. Enter or update a student's marks for a subject
8. Enter or update attendance counts for a subject
9. View an individual report or class summary
10. Export an individual report to `data/academic_report.txt`
11. Exit

Subject enrolment is represented by a student's subject-specific marks and/or
attendance records; an ungraded subject roster is not stored separately.

## CSV formats

Files use UTF-8, comma-separated headers, and `newline=""` handling.

| File | Columns |
|---|---|
| `students.csv` | `student_id,name,class_section` |
| `subjects.csv` | `subject_code,name,maximum_marks` |
| `marks.csv` | `student_id,subject_code,marks_obtained` |
| `attendance.csv` | `student_id,subject_code,classes_held,classes_attended` |

IDs are preserved as text. CSV headers are checked strictly. If a file is
missing it is created with the correct header; invalid headers or malformed
rows are reported rather than silently accepted. Individual CSV updates use a
temporary file followed by an atomic replacement. Keep backups before manually
editing stored data.

## Rules

- Student IDs and subject codes must be unique (case-insensitive).
- Required names and class/section fields cannot be blank.
- Marks must be numeric and within `0..subject maximum marks`.
- Classes held must be positive; attendance counts must be nonnegative and
  attended classes cannot exceed held classes.
- Grades are computed from the average of each recorded subject's percentage:
  A = 90–100, B = 80–89.99, C = 70–79.99, D = 60–69.99, E = 50–59.99,
  F = below 50. No marks is `N/A`.
- Attendance below 75% is flagged as low.

## Project layout

```text
main.py                 Console menu / entry point
models.py               Domain objects and report formatters
services.py             Academic operations and validation
repositories.py         CSV persistence
exceptions.py           Application exception hierarchy
utils.py                 Input parsing and text table helper
tests/test_system.py     unittest coverage using temporary directories
data/                    Sample CSV data (runtime files are created here)
docs/design.md           UML, workflow charts, and pseudocode
docs/testing.md          Test cases and exception-handling notes
```

## OOP and exception handling

`Person` and `AcademicReport` are abstract base classes. `Student` inherits
from `Person`; report subclasses override `format_text()`. Private model
attributes are exposed through validated properties. Students track associated
subject codes, while report and service objects compose student, marks,
attendance, and subject data. `AcademicService` coordinates work without
depending on the menu. `ValidationError`, `DuplicateRecordError`,
`RecordNotFoundError`, and `FileStorageError` give the console readable
messages for expected failures.

See [docs/design.md](docs/design.md) for diagrams and algorithms and
[docs/testing.md](docs/testing.md) for the test matrix and verification record.
