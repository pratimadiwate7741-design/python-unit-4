"""Domain models for student, subject, marks, attendance, and reports."""

from abc import ABC, abstractmethod
from math import isfinite

from exceptions import ValidationError


GRADE_SCALE = ((90, "A"), (80, "B"), (70, "C"), (60, "D"), (50, "E"))
LOW_ATTENDANCE_THRESHOLD = 75.0


def _required_text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("{} is required.".format(label))
    return value.strip()


class Person(ABC):
    """Abstract base type holding common personal details."""

    def __init__(self, name):
        self.name = name

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = _required_text(value, "Name")

    @abstractmethod
    def display_label(self):
        """Return a human-readable label for the person."""


class Student(Person):
    """A student owns associated subject, academic, and attendance data."""

    def __init__(self, student_id, name, class_section, subject_codes=None,
                 academic_records=None, attendance_records=None):
        self.student_id = student_id
        self.class_section = class_section
        self._subject_codes = set(subject_codes or [])
        self._academic_records = list(academic_records or [])
        self._attendance_records = list(attendance_records or [])
        super().__init__(name)

    @property
    def student_id(self):
        return self.__student_id

    @student_id.setter
    def student_id(self, value):
        self.__student_id = _required_text(str(value), "Student ID")

    @property
    def class_section(self):
        return self.__class_section

    @class_section.setter
    def class_section(self, value):
        self.__class_section = _required_text(value, "Class/section")

    @property
    def subject_codes(self):
        return frozenset(self._subject_codes)

    def add_subject(self, subject_code):
        self._subject_codes.add(_required_text(subject_code, "Subject code"))

    @property
    def academic_records(self):
        return tuple(self._academic_records)

    @property
    def attendance_records(self):
        return tuple(self._attendance_records)

    def add_academic_record(self, record):
        if not isinstance(record, AcademicRecord):
            raise ValidationError("Expected an AcademicRecord.")
        if record.student_id != self.student_id:
            raise ValidationError("Academic record belongs to a different student.")
        self._academic_records.append(record)

    def add_attendance_record(self, record):
        if not isinstance(record, AttendanceRecord):
            raise ValidationError("Expected an AttendanceRecord.")
        if record.student_id != self.student_id:
            raise ValidationError("Attendance record belongs to a different student.")
        self._attendance_records.append(record)

    def display_label(self):
        return "{} ({})".format(self.name, self.student_id)


class Subject:
    """A subject has a unique code, name, and maximum mark."""

    def __init__(self, subject_code, name, maximum_marks=100):
        self.subject_code = subject_code
        self.name = name
        self.maximum_marks = maximum_marks

    @property
    def subject_code(self):
        return self.__subject_code

    @subject_code.setter
    def subject_code(self, value):
        self.__subject_code = _required_text(str(value), "Subject code")

    @property
    def name(self):
        return self.__name

    @name.setter
    def name(self, value):
        self.__name = _required_text(value, "Subject name")

    @property
    def maximum_marks(self):
        return self.__maximum_marks

    @maximum_marks.setter
    def maximum_marks(self, value):
        try:
            maximum = float(value)
        except (TypeError, ValueError):
            raise ValidationError("Maximum marks must be numeric.")
        if not isfinite(maximum) or maximum <= 0:
            raise ValidationError("Maximum marks must be greater than zero.")
        self.__maximum_marks = maximum


class AcademicRecord:
    """Marks for one student, with total, average, and grade calculations."""

    def __init__(self, student_id, marks=None):
        self.student_id = _required_text(str(student_id), "Student ID")
        self._marks = {}
        for code, mark in (marks or {}).items():
            self.set_mark(code, mark, 100)

    @property
    def marks(self):
        return {code: value for code, (value, _maximum) in self._marks.items()}

    def set_mark(self, subject_code, mark, maximum_marks):
        code = _required_text(subject_code, "Subject code")
        try:
            value = float(mark)
            maximum = float(maximum_marks)
        except (TypeError, ValueError):
            raise ValidationError("Marks must be numeric.")
        if not isfinite(value) or not isfinite(maximum) or maximum <= 0:
            raise ValidationError("Marks and maximum marks must be finite values.")
        if value < 0 or value > maximum:
            raise ValidationError("Marks must be between 0 and {}.".format(maximum))
        self._marks[code] = (value, maximum)

    @property
    def total(self):
        return sum(value for value, _maximum in self._marks.values())

    @property
    def average(self):
        if not self._marks:
            return 0.0
        percentages = [
            value / maximum * 100 for value, maximum in self._marks.values()
        ]
        return sum(percentages) / len(percentages)

    @property
    def grade(self):
        if not self._marks:
            return "N/A"
        for boundary, grade in GRADE_SCALE:
            if self.average >= boundary:
                return grade
        return "F"


class AttendanceRecord:
    """Attendance counts for one student and subject."""

    def __init__(self, student_id, subject_code, classes_held, classes_attended):
        self.student_id = _required_text(str(student_id), "Student ID")
        self.subject_code = _required_text(subject_code, "Subject code")
        self.classes_held = self._count(classes_held, "Classes held")
        self.classes_attended = self._count(classes_attended, "Classes attended")
        if self.classes_held <= 0:
            raise ValidationError("Classes held must be greater than zero.")
        if self.classes_attended > self.classes_held:
            raise ValidationError("Classes attended cannot exceed classes held.")

    @staticmethod
    def _count(value, label):
        try:
            parsed = int(value)
        except (TypeError, ValueError):
            raise ValidationError("{} must be a whole number.".format(label))
        if parsed < 0:
            raise ValidationError("{} cannot be negative.".format(label))
        return parsed

    @property
    def percentage(self):
        return self.classes_attended / self.classes_held * 100

    @property
    def is_low(self):
        return self.percentage < LOW_ATTENDANCE_THRESHOLD


class AcademicReport(ABC):
    """Abstract report with polymorphic text formatting."""

    @abstractmethod
    def format_text(self):
        """Return this report as printable text."""


class StudentAcademicReport(AcademicReport):
    def __init__(self, student, marks, attendance, subjects):
        self.student = student
        self.marks = marks
        self.attendance = attendance
        self.subjects = subjects

    def format_text(self):
        lines = [
            "Student Academic Report",
            "Student: {} | Class: {}".format(
                self.student.display_label(), self.student.class_section
            ),
            "",
            "Subject marks:",
        ]
        if self.marks:
            academic = AcademicRecord(self.student.student_id)
            for record in self.marks:
                subject = self.subjects.get(record["subject_code"])
                maximum = subject.maximum_marks if subject else 100
                title = subject.name if subject else record["subject_code"]
                academic.set_mark(
                    record["subject_code"], record["marks_obtained"], maximum
                )
                lines.append(
                    "  {}: {:.2f}/{}".format(
                        title, academic.marks[record["subject_code"]],
                        "{:g}".format(maximum)
                    )
                )
            lines.append(
                "Total: {:.2f} | Average: {:.2f} | Grade: {}".format(
                    academic.total, academic.average, academic.grade
                )
            )
        else:
            lines.append("  No marks recorded.")
        lines.extend(["", "Attendance:"])
        if self.attendance:
            for record in self.attendance:
                subject = self.subjects.get(record.subject_code)
                title = subject.name if subject else record.subject_code
                flag = " (LOW)" if record.is_low else ""
                lines.append(
                    "  {}: {}/{} ({:.2f}%){}".format(
                        title, record.classes_attended, record.classes_held,
                        record.percentage, flag
                    )
                )
        else:
            lines.append("  No attendance recorded.")
        return "\n".join(lines)


class ClassAcademicReport(AcademicReport):
    def __init__(self, rows):
        self.rows = rows

    def format_text(self):
        lines = ["Class Academic Summary", "ID | Student | Class | Average | Grade"]
        if not self.rows:
            lines.append("No students found.")
        for student, academic in self.rows:
            average = "{:.2f}".format(academic.average) if academic.marks else "N/A"
            lines.append(
                "{} | {} | {} | {} | {}".format(
                    student.student_id, student.name, student.class_section,
                    average, academic.grade
                )
            )
        return "\n".join(lines)
