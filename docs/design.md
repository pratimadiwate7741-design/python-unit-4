# Design notes

## UML class diagram

```mermaid
classDiagram
    class Person {
        <<abstract>>
        -name: str
        +display_label()* str
    }
    class Student {
        -student_id: str
        -class_section: str
        -subject_codes: set
        +display_label() str
        +add_subject(code)
    }
    class Subject {
        -subject_code: str
        -name: str
        -maximum_marks: float
    }
    class AcademicRecord {
        -student_id: str
        -marks: dict
        +total: float
        +average: float
        +grade: str
        +set_mark(code, mark, maximum)
    }
    class AttendanceRecord {
        +student_id: str
        +subject_code: str
        +classes_held: int
        +classes_attended: int
        +percentage: float
        +is_low: bool
    }
    class AcademicReport {
        <<abstract>>
        +format_text()* str
    }
    class StudentAcademicReport {
        +format_text() str
    }
    class ClassAcademicReport {
        +format_text() str
    }
    class AcademicService {
        +add_student()
        +update_student()
        +delete_student()
        +add_subject()
        +update_mark()
        +set_attendance()
        +student_report()
        +class_report()
    }
    class CsvRepository {
        +load() list
        +save(rows)
    }
    Person <|-- Student
    AcademicReport <|-- StudentAcademicReport
    AcademicReport <|-- ClassAcademicReport
    StudentAcademicReport o-- Student
    StudentAcademicReport o-- AttendanceRecord
    AcademicService --> CsvRepository
    AcademicService --> Subject
    AcademicService --> AcademicRecord
    AcademicService --> AttendanceRecord
    Student "1" *-- "0..*" AcademicRecord : owns in memory
    Student "1" *-- "0..*" AttendanceRecord : owns in memory
```

## Main-menu flow

```mermaid
flowchart TD
    A([Start]) --> B[Initialize CSV repositories]
    B --> C[Display menu and read choice]
    C --> D{Choice valid?}
    D -- No --> E[Show actionable error]
    E --> C
    D -- Yes --> F[Dispatch to service workflow]
    F --> G{Expected application error?}
    G -- Yes --> H[Display readable error]
    G -- No --> I[Display result]
    H --> J{Exit chosen?}
    I --> J
    J -- No --> C
    J -- Yes --> K([End])
```

## Student CRUD flow

```mermaid
flowchart TD
    A([CRUD request]) --> B{Operation}
    B -- Create --> C[Validate required fields and unique ID]
    C --> D{Valid?}
    D -- No --> X[Raise readable validation/duplicate error]
    D -- Yes --> E[Append student row]
    B -- Read/Search --> F[Load and validate CSV]
    F --> G[Find exact ID or case-insensitive text matches]
    B -- Update --> H[Find existing ID]
    H --> I{Found?}
    I -- No --> Y[Raise not-found error]
    I -- Yes --> J[Validate changed fields and save]
    B -- Delete --> K[Find existing ID]
    K --> L{Found?}
    L -- No --> Y
    L -- Yes --> M[Remove linked marks and attendance]
    M --> N[Remove student row]
    E --> O([Return result])
    G --> O
    J --> O
    N --> O
```

## Marks and attendance flows

```mermaid
flowchart LR
    subgraph Marks
        M1[Read student, subject, marks] --> M2{Student and subject exist?}
        M2 -- No --> ME[Not-found error]
        M2 -- Yes --> M3{0 <= marks <= maximum?}
        M3 -- No --> ME2[Validation error]
        M3 -- Yes --> M4[Insert or replace student-subject mark]
        M4 --> M5[Calculate total and mean subject percentage]
        M5 --> M6[Apply grade thresholds]
    end
    subgraph Attendance
        A1[Read student, subject, held, attended] --> A2{Student and subject exist?}
        A2 -- No --> AE[Not-found error]
        A2 -- Yes --> A3{held > 0 and 0 <= attended <= held?}
        A3 -- No --> AE2[Validation error]
        A3 -- Yes --> A4[Insert or replace attendance record]
        A4 --> A5[percentage = attended / held * 100]
        A5 --> A6{percentage < 75%?}
        A6 -- Yes --> A7[Flag low attendance]
        A6 -- No --> A8[Report percentage]
    end
```

## Pseudocode

### Create or update marks

```text
find student by ID; fail clearly if absent
find subject by code; fail clearly if absent
parse marks as a number
if marks < 0 or marks > subject maximum: reject
load marks CSV and validate its header/rows
if (student ID, subject code) already exists:
    replace its value
else:
    append a new row
write complete CSV through a temporary file and atomic replacement
```

### Calculate student summary

```text
for each recorded subject mark:
    total += mark
    percentage = mark / subject maximum * 100
average = mean(subject percentages), or 0 when there are no marks
grade = first matching threshold from A(90), B(80), C(70), D(60), E(50);
        otherwise F; show N/A when there are no marks
for each attendance row:
    percentage = attended / held * 100
    show LOW when percentage < 75
format report as console text
```
