import csv
import os
import tempfile
import unittest

from exceptions import (
    DuplicateRecordError, FileStorageError, RecordNotFoundError, ValidationError,
)
from models import AcademicRecord, AttendanceRecord, Student, Subject
from repositories import CsvRepository
from services import AcademicService
from utils import parse_integer, parse_number


class ModelTests(unittest.TestCase):
    def test_student_inherits_person_and_encapsulates_validated_fields(self):
        student = Student("S1", "Asha", "10-A")
        student.add_subject("MATH")
        self.assertEqual(student.display_label(), "Asha (S1)")
        self.assertEqual(student.subject_codes, frozenset({"MATH"}))
        with self.assertRaises(ValidationError):
            student.name = " "

    def test_subject_and_marks_boundaries_and_grade(self):
        subject = Subject("MATH", "Mathematics", 100)
        academic = AcademicRecord("S1")
        academic.set_mark(subject.subject_code, 90, subject.maximum_marks)
        self.assertEqual(academic.total, 90)
        self.assertEqual(academic.average, 90)
        self.assertEqual(academic.grade, "A")
        with self.assertRaises(ValidationError):
            academic.set_mark("MATH", 101, 100)

    def test_grade_below_fifty_is_f(self):
        academic = AcademicRecord("S1", {"SCI": 49})
        self.assertEqual(academic.grade, "F")

    def test_empty_marks_have_no_grade(self):
        academic = AcademicRecord("S1")
        self.assertEqual(academic.average, 0)
        self.assertEqual(academic.grade, "N/A")

    def test_attendance_percentage_and_low_threshold(self):
        self.assertAlmostEqual(AttendanceRecord("S1", "M", 4, 3).percentage, 75)
        self.assertFalse(AttendanceRecord("S1", "M", 4, 3).is_low)
        self.assertTrue(AttendanceRecord("S1", "M", 4, 2).is_low)
        with self.assertRaises(ValidationError):
            AttendanceRecord("S1", "M", 3, 4)


class UtilityTests(unittest.TestCase):
    def test_numeric_validation(self):
        self.assertEqual(parse_integer("0", "Count", minimum=0), 0)
        self.assertEqual(parse_number("100", "Marks", minimum=0, maximum=100), 100)
        with self.assertRaises(ValidationError):
            parse_number("nan", "Marks", minimum=0, maximum=100)
        for value in ("abc", "-1"):
            with self.assertRaises(ValidationError):
                parse_integer(value, "Count", minimum=0)


class RepositoryTests(unittest.TestCase):
    def test_missing_file_is_created_and_round_trip_works(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "records.csv")
            repository = CsvRepository(path, ("id", "value"))
            self.assertEqual(repository.load(), [])
            repository.save([{"id": "01", "value": "A"}])
            self.assertEqual(repository.load(), [{"id": "01", "value": "A"}])

    def test_wrong_header_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "records.csv")
            with open(path, "w", encoding="utf-8", newline="") as stream:
                stream.write("wrong,header\n")
            repository = CsvRepository(path, ("id", "value"))
            with self.assertRaises(FileStorageError):
                repository.load()

    def test_short_malformed_row_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "records.csv")
            with open(path, "w", encoding="utf-8", newline="") as stream:
                stream.write("id,value\n1\n")
            repository = CsvRepository(path, ("id", "value"))
            with self.assertRaises(FileStorageError):
                repository.load()


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.service = AcademicService(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_student_crud_and_case_insensitive_search(self):
        self.service.add_student("S001", "Asha Rao", "10-A")
        self.assertEqual(len(self.service.list_students()), 1)
        self.assertEqual(self.service.search_students("asha")[0].student_id, "S001")
        updated = self.service.update_student("s001", name="Asha R.", class_section="10-B")
        self.assertEqual(updated.name, "Asha R.")
        self.assertEqual(updated.class_section, "10-B")
        with self.assertRaises(DuplicateRecordError):
            self.service.add_student("S001", "Duplicate", "10-A")
        with self.assertRaises(RecordNotFoundError):
            self.service.update_student("missing", name="Nobody")
        self.service.delete_student("S001")
        self.assertEqual(self.service.list_students(), [])
        with self.assertRaises(RecordNotFoundError):
            self.service.delete_student("S001")

    def test_subject_marks_attendance_and_report(self):
        self.service.add_student("S1", "Mina", "9-C")
        self.service.add_subject("ENG", "English", 50)
        self.service.update_mark("S1", "ENG", 45)
        attendance = self.service.set_attendance("S1", "ENG", 20, 14)
        self.assertEqual(attendance.percentage, 70)
        self.assertTrue(attendance.is_low)
        report = self.service.student_report("S1").format_text()
        self.assertIn("45.00/50", report)
        self.assertIn("LOW", report)
        self.assertIn("Grade: A", report)
        self.assertIn("Mina", self.service.class_report().format_text())

    def test_marks_are_upserted_and_validated(self):
        self.service.add_student("S1", "Mina", "9-C")
        self.service.add_subject("ENG", "English", 50)
        self.service.update_mark("S1", "ENG", 30)
        self.service.update_mark("S1", "ENG", 40)
        rows = self.service.marks_repo.load()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["marks_obtained"], "40")
        with self.assertRaises(ValidationError):
            self.service.update_mark("S1", "ENG", 51)

    def test_attendance_update_and_relationship_validation(self):
        self.service.add_student("S1", "Mina", "9-C")
        self.service.add_subject("ENG", "English")
        self.service.set_attendance("S1", "ENG", 10, 8)
        self.service.set_attendance("S1", "ENG", 20, 18)
        self.assertEqual(len(self.service.attendance_repo.load()), 1)
        with self.assertRaises(ValidationError):
            self.service.set_attendance("S1", "ENG", 2, 3)
        with self.assertRaises(RecordNotFoundError):
            self.service.update_mark("missing", "ENG", 5)

    def test_delete_removes_linked_records_and_export_writes_text(self):
        self.service.add_student("S1", "Mina", "9-C")
        self.service.add_subject("ENG", "English")
        self.service.update_mark("S1", "ENG", 80)
        self.service.set_attendance("S1", "ENG", 10, 9)
        report_path = os.path.join(self.temp.name, "report.txt")
        self.service.export_student_report("S1", report_path)
        with open(report_path, "r", encoding="utf-8") as stream:
            self.assertIn("Student Academic Report", stream.read())
        self.service.delete_student("S1")
        self.assertEqual(self.service.marks_repo.load(), [])
        self.assertEqual(self.service.attendance_repo.load(), [])

    def test_report_empty_class_and_missing_subject(self):
        self.assertIn("No students found", self.service.class_report().format_text())
        with self.assertRaises(RecordNotFoundError):
            self.service.student_report("missing")


class ConsoleTests(unittest.TestCase):
    def test_menu_rejects_bad_choice_then_exits(self):
        with tempfile.TemporaryDirectory() as directory:
            service = AcademicService(directory)
            responses = iter(["99", "11"])
            output = []
            from main import run
            run(service, input_fn=lambda prompt: next(responses), output_fn=output.append)
            self.assertTrue(any("from 1 to 11" in line for line in output))
            self.assertIn("Goodbye.", output)


if __name__ == "__main__":
    unittest.main()
