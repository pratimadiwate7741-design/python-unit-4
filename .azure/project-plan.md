# Student Academic Management System

**Status:** Approved
**Created:** 2026-12-01
**Mode:** Local implementation

## 1. Overview

Build a local, menu-driven Python console application for maintaining student academic records. The system will use object-oriented programming, standard-library CSV/text-file handling, exception handling, and unit testing. It will not use Azure hosting or services.

The deliverable is an educational source project plus supporting diagrams and documentation. It will run in a local terminal and persist records in CSV files.

## 2. Goals and Requirements

- Provide full student CRUD operations: create, view, search, update, and delete records.
- Manage subject information and associate subjects with students.
- Record subject marks, calculate totals and averages, and assign grades.
- Record attendance by subject or student and calculate attendance percentage.
- Generate student summaries, subject summaries, and academic reports in the console.
- Demonstrate encapsulation, inheritance, polymorphism, and abstraction where appropriate.
- Handle invalid input, duplicate IDs, missing records, and file errors with clear messages.
- Persist and reload data using local CSV files with safe read/write behavior.
- Include class diagrams, flowcharts, pseudocode, test cases, and documentation.

### Confirmed choices

- Interface: Console
- Language: Python
- Runtime: Python standard library
- Persistence: CSV files
- Authentication: Not required
- Cloud/Azure hosting: Not required

## 3. Architecture and Data Flow

The application will use a layered console architecture:

1. **Console UI layer** validates menu choices and presents prompts/output.
2. **Service/controller layer** coordinates CRUD and reporting workflows.
3. **Domain model layer** contains `Person`, `Student`, `Subject`, `AcademicRecord`, `AttendanceRecord`, and `AcademicReport` objects.
4. **Repository/file layer** loads and saves CSV data.

### Data flow

The menu reads user input, delegates operations to an academic service, calls domain methods for calculations, and uses repositories to read or write CSV data. Results are returned to the console as formatted text.

## 4. Implementation Plan

### Core modules

- `main.py`: application entry point and menu loop.
- `models.py`: domain classes and OOP relationships.
- `services.py`: student, subject, marks, attendance, and report operations.
- `repositories.py`: CSV serialization and deserialization.
- `exceptions.py`: custom application exceptions.
- `utils.py`: input validation and formatting helpers.
- `tests/`: unit tests and CSV test fixtures.

### Domain classes

- `Person`: abstract base for shared personal attributes.
- `Student`: inherits `Person`; stores a student ID, name, class/section, and subjects.
- `Subject`: stores a subject code, name, and maximum marks.
- `AcademicRecord`: stores marks for each subject and calculates total, average, and grade.
- `AttendanceRecord`: stores classes held and attended, and calculates attendance percentage.
- `AcademicReport`: produces summary text for a student or the full class.
- `StudentManager` / `AcademicService`: coordinates validation and CRUD workflows.
- `CsvRepository`: loads and saves records using `csv.DictReader` and `csv.DictWriter`.

### OOP behavior

- Encapsulation: private fields with validated properties or getters/setters.
- Inheritance: `Person` as a base class for `Student`.
- Polymorphism: shared report formatting or export behavior overridden by report types.
- Abstraction: abstract method(s) in a base report or repository interface.
- Composition: a `Student` owns academic and attendance records.

### Student CRUD

- Create: validate a unique student ID and required personal fields.
- Read: list all students or search by ID/name.
- Update: edit permitted fields while preserving data integrity.
- Delete: confirm deletion and remove linked records consistently.

### Academic calculations

- Calculate subject marks total and average.
- Assign a grade using a documented scale, for example:
  - A: 90–100
  - B: 80–89
  - C: 70–79
  - D: 60–69
  - E: 50–59
  - F: below 50
- Calculate attendance percentage as `(classes attended / classes held) × 100`.
- Flag low attendance using a documented threshold, with 75% as the default threshold.
- Marks and held-class counts must reject negative or invalid values.

### CSV/text storage

Use separate local CSV files:

- `students.csv`: student ID, name, class/section.
- `subjects.csv`: subject code, name, maximum marks.
- `marks.csv`: student ID, subject code, marks obtained.
- `attendance.csv`: student ID, subject code, classes held, classes attended.

Repositories should create the CSV files when absent, use `utf-8` encoding and `newline=""`, validate headers, preserve IDs, and report file errors without crashing.

## 5. Console Workflows

The main menu will include:

1. Add student
2. View all students
3. Search student
4. Update student
5. Delete student
6. Manage subjects
7. Enter or update marks
8. Enter or update attendance
9. View academic report
10. Export/report to text
11. Exit

Workflows will return to the main menu after success or a handled error. Invalid menu choices and malformed numeric input will be rejected with actionable messages.

## 6. Design System & UI

**Component Library:** Console text UI primitives

The interface is terminal-only. It will use numbered menus, labeled prompts, aligned tabular output, blank lines between sections, and consistent success/error prefixes. There is no graphical component library or Azure-hosted UI.

## 7. Data Validation and Exception Handling

- Reject empty required fields and duplicate student or subject IDs.
- Use integer/decimal parsing with range validation.
- Prevent marks from exceeding a subject's maximum marks.
- Prevent attended classes from exceeding classes held.
- Use custom exceptions such as `ValidationError`, `RecordNotFoundError`, `DuplicateRecordError`, and `FileStorageError`.
- Catch CSV and OS I/O errors and present a readable console message.
- Avoid silently overwriting invalid or missing records.

## 8. Testing and Quality

Use Python's `unittest` framework and temporary CSV files.

Test coverage will include:

- Student create/read/update/delete behavior.
- Subject validation.
- Duplicate IDs and missing records.
- Average, total, and grade calculations.
- Attendance percentage and low-attendance detection.
- CSV load/save round trips.
- Malformed CSV and missing-file handling.
- Invalid numeric input and boundary values.
- Console menu routing and report text.

Run tests with:

```text
python -m unittest discover -s tests -v
```

## 9. Documentation and Deliverables

Include:

- `README.md` with setup, usage, CSV format, and command instructions.
- UML class diagram showing inheritance and composition relationships.
- Flowcharts for the main menu, student CRUD, mark calculation, and attendance calculation.
- Pseudocode for major algorithms.
- Test-case table and test results.
- Short report explaining OOP concepts and exception handling.
- Sample CSV files and sample console output.

No Azure deployment artifacts, web server, database, or third-party packages are part of this local project.

## 10. Risks and Open Decisions

- The CSVs and in-memory objects must remain synchronized after updates and deletes.
- Grade and attendance thresholds should remain configurable constants or helper methods.
- CSV corruption or changes to column headers should be detected rather than silently accepted.
- Subject-to-mark relationships require consistent subject codes across CSV files.

No remaining requirements are blocked for implementation planning. Final confirmation is required before scaffolding.
