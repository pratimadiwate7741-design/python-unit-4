"""Academic workflows and validation, independent of the console UI."""

import os

from exceptions import DuplicateRecordError, RecordNotFoundError, ValidationError
from models import (
    AcademicRecord, AttendanceRecord, ClassAcademicReport, Student,
    StudentAcademicReport, Subject,
)
from repositories import CsvRepository
from utils import parse_integer, parse_number


STUDENT_FIELDS = ("student_id", "name", "class_section")
SUBJECT_FIELDS = ("subject_code", "name", "maximum_marks")
MARK_FIELDS = ("student_id", "subject_code", "marks_obtained")
ATTENDANCE_FIELDS = (
    "student_id", "subject_code", "classes_held", "classes_attended"
)


class AcademicService:
    def __init__(self, data_dir="data"):
        self.data_dir = os.path.abspath(data_dir)
        self.students_repo = CsvRepository(
            os.path.join(self.data_dir, "students.csv"), STUDENT_FIELDS
        )
        self.subjects_repo = CsvRepository(
            os.path.join(self.data_dir, "subjects.csv"), SUBJECT_FIELDS
        )
        self.marks_repo = CsvRepository(
            os.path.join(self.data_dir, "marks.csv"), MARK_FIELDS
        )
        self.attendance_repo = CsvRepository(
            os.path.join(self.data_dir, "attendance.csv"), ATTENDANCE_FIELDS
        )

    def list_students(self):
        return [
            Student(row["student_id"], row["name"], row["class_section"])
            for row in self.students_repo.load()
        ]

    def get_student(self, student_id):
        student = self._find_student(student_id)
        student_marks = [
            row for row in self.marks_repo.load()
            if row["student_id"] == student.student_id
        ]
        student_attendance = [
            row for row in self.attendance_repo.load()
            if row["student_id"] == student.student_id
        ]
        subject_lookup = {
            item.subject_code.casefold(): item for item in self.list_subjects()
        }
        subjects = {row["subject_code"] for row in student_marks}
        subjects.update(row["subject_code"] for row in student_attendance)
        for code in subjects:
            if code.casefold() not in subject_lookup:
                raise ValidationError(
                    "Academic data references unknown subject code '{}'.".format(code)
                )
            student.add_subject(code)
        academic = AcademicRecord(student.student_id)
        for row in student_marks:
            subject = subject_lookup[row["subject_code"].casefold()]
            academic.set_mark(
                row["subject_code"], row["marks_obtained"], subject.maximum_marks
            )
        if student_marks:
            student.add_academic_record(academic)
        for row in student_attendance:
            student.add_attendance_record(AttendanceRecord(
                row["student_id"], row["subject_code"],
                row["classes_held"], row["classes_attended"]
            ))
        return student

    def search_students(self, query):
        query = query.strip().casefold()
        if not query:
            raise ValidationError("Search text cannot be empty.")
        return [
            student for student in self.list_students()
            if query in student.student_id.casefold()
            or query in student.name.casefold()
            or query in student.class_section.casefold()
        ]

    def add_student(self, student_id, name, class_section):
        student = Student(student_id, name, class_section)
        rows = self.students_repo.load()
        if any(row["student_id"].casefold() == student.student_id.casefold()
               for row in rows):
            raise DuplicateRecordError(
                "Student ID '{}' already exists.".format(student.student_id)
            )
        rows.append({
            "student_id": student.student_id,
            "name": student.name,
            "class_section": student.class_section,
        })
        self.students_repo.save(rows)
        return student

    def update_student(self, student_id, name=None, class_section=None):
        rows = self.students_repo.load()
        target = self._row_by_id(rows, student_id, "student_id", "student")
        if name is not None:
            target["name"] = Student(student_id, name, target["class_section"]).name
        if class_section is not None:
            target["class_section"] = Student(
                student_id, target["name"], class_section
            ).class_section
        self.students_repo.save(rows)
        return Student(target["student_id"], target["name"], target["class_section"])

    def delete_student(self, student_id):
        rows = self.students_repo.load()
        student = self._row_by_id(rows, student_id, "student_id", "student")
        student_id = student["student_id"]
        self.marks_repo.save([
            row for row in self.marks_repo.load() if row["student_id"] != student_id
        ])
        self.attendance_repo.save([
            row for row in self.attendance_repo.load()
            if row["student_id"] != student_id
        ])
        self.students_repo.save([
            row for row in rows if row["student_id"] != student_id
        ])

    def list_subjects(self):
        return [
            Subject(row["subject_code"], row["name"], row["maximum_marks"])
            for row in self.subjects_repo.load()
        ]

    def add_subject(self, subject_code, name, maximum_marks=100):
        subject = Subject(subject_code, name, maximum_marks)
        rows = self.subjects_repo.load()
        if any(row["subject_code"].casefold() == subject.subject_code.casefold()
               for row in rows):
            raise DuplicateRecordError(
                "Subject code '{}' already exists.".format(subject.subject_code)
            )
        rows.append({
            "subject_code": subject.subject_code,
            "name": subject.name,
            "maximum_marks": "{:g}".format(subject.maximum_marks),
        })
        self.subjects_repo.save(rows)
        return subject

    def update_mark(self, student_id, subject_code, marks_obtained):
        student = self._find_student(student_id)
        subject = self._find_subject(subject_code)
        mark = parse_number(
            marks_obtained, "Marks", minimum=0, maximum=subject.maximum_marks
        )
        rows = self.marks_repo.load()
        matching = [
            row for row in rows
            if row["student_id"] == student.student_id
            and row["subject_code"].casefold() == subject.subject_code.casefold()
        ]
        if matching:
            matching[0]["marks_obtained"] = "{:g}".format(mark)
        else:
            rows.append({
                "student_id": student.student_id,
                "subject_code": subject.subject_code,
                "marks_obtained": "{:g}".format(mark),
            })
        self.marks_repo.save(rows)

    def set_attendance(self, student_id, subject_code, classes_held,
                       classes_attended):
        student = self._find_student(student_id)
        subject = self._find_subject(subject_code)
        held = parse_integer(classes_held, "Classes held", minimum=1)
        attended = parse_integer(classes_attended, "Classes attended", minimum=0)
        record = AttendanceRecord(student.student_id, subject.subject_code, held, attended)
        rows = self.attendance_repo.load()
        matching = [
            row for row in rows
            if row["student_id"] == student.student_id
            and row["subject_code"].casefold() == subject.subject_code.casefold()
        ]
        replacement = {
            "student_id": student.student_id,
            "subject_code": subject.subject_code,
            "classes_held": str(record.classes_held),
            "classes_attended": str(record.classes_attended),
        }
        if matching:
            matching[0].update(replacement)
        else:
            rows.append(replacement)
        self.attendance_repo.save(rows)
        return record

    def student_report(self, student_id):
        student = self.get_student(student_id)
        marks = [
            row for row in self.marks_repo.load()
            if row["student_id"] == student.student_id
        ]
        attendance = list(student.attendance_records)
        subjects = {item.subject_code: item for item in self.list_subjects()}
        return StudentAcademicReport(student, marks, attendance, subjects)

    def class_report(self):
        subjects = {item.subject_code: item for item in self.list_subjects()}
        mark_rows = self.marks_repo.load()
        rows = []
        for student in self.list_students():
            academic = AcademicRecord(student.student_id)
            for mark in mark_rows:
                if mark["student_id"] == student.student_id:
                    subject = subjects.get(mark["subject_code"])
                    if not subject:
                        raise ValidationError(
                            "Marks reference unknown subject code '{}'.".format(
                                mark["subject_code"]
                            )
                        )
                    academic.set_mark(
                        mark["subject_code"], mark["marks_obtained"],
                        subject.maximum_marks
                    )
            rows.append((student, academic))
        return ClassAcademicReport(rows)

    def export_student_report(self, student_id, destination=None):
        text = self.student_report(student_id).format_text()
        path = destination or os.path.join(self.data_dir, "academic_report.txt")
        try:
            with open(path, "w", encoding="utf-8", newline="") as stream:
                stream.write(text + "\n")
        except OSError as exc:
            from exceptions import FileStorageError
            raise FileStorageError("Cannot export report: {}".format(exc))
        return path

    def _find_student(self, student_id):
        student_id = str(student_id).strip()
        for row in self.students_repo.load():
            if row["student_id"].casefold() == student_id.casefold():
                return Student(row["student_id"], row["name"], row["class_section"])
        raise RecordNotFoundError("Student '{}' was not found.".format(student_id))

    def _find_subject(self, subject_code):
        subject_code = str(subject_code).strip()
        for row in self.subjects_repo.load():
            if row["subject_code"].casefold() == subject_code.casefold():
                return Subject(row["subject_code"], row["name"], row["maximum_marks"])
        raise RecordNotFoundError(
            "Subject '{}' was not found.".format(subject_code)
        )

    @staticmethod
    def _row_by_id(rows, identifier, key, label):
        for row in rows:
            if row[key].casefold() == str(identifier).strip().casefold():
                return row
        raise RecordNotFoundError(
            "{} '{}' was not found.".format(label.capitalize(), identifier)
        )
