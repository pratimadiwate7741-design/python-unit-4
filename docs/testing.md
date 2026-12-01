# Testing and exception handling

## Automated test cases

Run using `python -m unittest discover -s tests -v`. All persistence tests use
temporary directories and do not modify the sample CSV files in `data/`.

| Area | Case | Expected result |
|---|---|---|
| Models | Student identity and subject association | Validated label and associated code |
| Models | Marks at grade boundary | Correct total, percentage average, and grade |
| Models | Empty marks / mark exceeds maximum | `N/A` or `ValidationError` |
| Models | Attendance at 75%, below threshold, attended > held | Boundary flag and validation |
| Utilities | Integer and decimal valid/boundary/invalid inputs | Parsed values or `ValidationError` |
| Repository | Missing CSV and round-trip | Header created; text IDs/data preserved |
| Repository | Incorrect header or short row | `FileStorageError` |
| Student service | Create/read/search/update/delete | CRUD persists; search is case-insensitive |
| Student service | Duplicate ID and missing record | Dedicated exceptions |
| Academic service | Subject, marks upsert, max-marks boundary | Valid mark stored once; invalid mark rejected |
| Academic service | Attendance upsert and invalid counts | Valid update stored once; violation rejected |
| Academic service | Student/class reports and export | Expected report text and exported text file |
| Console | Invalid menu choice then exit | Actionable message and clean exit |

## Exception handling policy

| Exception | Typical cause | Console behavior |
|---|---|---|
| `ValidationError` | Blank field, malformed number, out-of-range mark/count | Explain the invalid value and return to menu |
| `DuplicateRecordError` | Existing student ID or subject code | Explain the duplicate without overwriting |
| `RecordNotFoundError` | Unknown student or subject | Explain which record was not found |
| `FileStorageError` | Unwritable storage, invalid CSV header/row, read/write error | Show storage context; do not silently continue |
| `EOFError` / `KeyboardInterrupt` | Terminal input ends or user interrupts | Exit the menu cleanly |

Repositories create missing files with their headers, validate existing headers
and row widths, use UTF-8 and CSV-safe newline handling, and replace a single
file atomically. A malformed file raises an application exception so it can be
corrected instead of being silently overwritten.

## Verification result

Verified with Python 3.14 using:

```text
py -3.14 -m unittest discover -s tests -v
Ran 16 tests
OK
```

The test suite is standard-library-only.

## Example console session

```text
=== Student Academic Management System ===
1. Add student
...
Choose an option (1-11): 1
Student ID: STU-001
Name: Asha Rao
Class/section: 10-A
[SUCCESS] Added Asha Rao (STU-001).

Choose an option (1-11): 11
Goodbye.
```
