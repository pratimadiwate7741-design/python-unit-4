"""Entry point and numbered console menu for the academic management system."""

from exceptions import AcademicSystemError
from services import AcademicService
from utils import print_table, prompt_required


MENU = """
=== Student Academic Management System ===
1. Add student
2. View all students
3. Search student
4. Update student
5. Delete student
6. Manage subjects
7. Enter or update marks
8. Enter or update attendance
9. View academic report
10. Export report to text
11. Exit
"""


def _show_subjects(service):
    subjects = service.list_subjects()
    if not subjects:
        print("No subjects found.")
        return
    print_table(
        ["Code", "Subject", "Maximum marks"],
        [[item.subject_code, item.name, "{:g}".format(item.maximum_marks)]
         for item in subjects],
    )


def run(service=None, input_fn=input, output_fn=print):
    """Run the menu; injectable functions keep menu routing testable."""
    service = service or AcademicService()
    while True:
        output_fn(MENU)
        try:
            choice = input_fn("Choose an option (1-11): ").strip()
            if choice == "1":
                student = service.add_student(
                    prompt_required("Student ID: ", input_fn),
                    prompt_required("Name: ", input_fn),
                    prompt_required("Class/section: ", input_fn),
                )
                output_fn("[SUCCESS] Added {}.".format(student.display_label()))
            elif choice == "2":
                students = service.list_students()
                if students:
                    print_table(
                        ["Student ID", "Name", "Class/section"],
                        [[s.student_id, s.name, s.class_section] for s in students],
                    )
                else:
                    output_fn("No students found.")
            elif choice == "3":
                matches = service.search_students(
                    prompt_required("Search ID, name, or class: ", input_fn)
                )
                if matches:
                    print_table(
                        ["Student ID", "Name", "Class/section"],
                        [[s.student_id, s.name, s.class_section] for s in matches],
                    )
                else:
                    output_fn("No matching students found.")
            elif choice == "4":
                student_id = prompt_required("Student ID to update: ", input_fn)
                name = input_fn("New name (leave blank to keep current): ").strip()
                section = input_fn(
                    "New class/section (leave blank to keep current): "
                ).strip()
                student = service.update_student(
                    student_id, name=name or None, class_section=section or None
                )
                output_fn("[SUCCESS] Updated {}.".format(student.display_label()))
            elif choice == "5":
                student_id = prompt_required("Student ID to delete: ", input_fn)
                confirmation = input_fn(
                    "Delete student and linked marks/attendance? (y/N): "
                ).strip().casefold()
                if confirmation == "y":
                    service.delete_student(student_id)
                    output_fn("[SUCCESS] Student and linked records deleted.")
                else:
                    output_fn("Deletion cancelled.")
            elif choice == "6":
                output_fn("1. Add subject\n2. List subjects")
                action = input_fn("Choose subject action: ").strip()
                if action == "1":
                    code = prompt_required("Subject code: ", input_fn)
                    name = prompt_required("Subject name: ", input_fn)
                    maximum = input_fn("Maximum marks [100]: ").strip() or "100"
                    subject = service.add_subject(code, name, maximum)
                    output_fn("[SUCCESS] Added subject {}.".format(subject.name))
                elif action == "2":
                    _show_subjects(service)
                else:
                    output_fn("[ERROR] Choose 1 or 2.")
            elif choice == "7":
                student_id = prompt_required("Student ID: ", input_fn)
                subject_code = prompt_required("Subject code: ", input_fn)
                marks = prompt_required("Marks obtained: ", input_fn)
                service.update_mark(student_id, subject_code, marks)
                output_fn("[SUCCESS] Marks saved.")
            elif choice == "8":
                student_id = prompt_required("Student ID: ", input_fn)
                subject_code = prompt_required("Subject code: ", input_fn)
                held = prompt_required("Classes held: ", input_fn)
                attended = prompt_required("Classes attended: ", input_fn)
                record = service.set_attendance(
                    student_id, subject_code, held, attended
                )
                output_fn(
                    "[SUCCESS] Attendance saved: {:.2f}%{}.".format(
                        record.percentage,
                        " (LOW)" if record.is_low else ""
                    )
                )
            elif choice == "9":
                output_fn("1. Student report\n2. Class summary")
                report_choice = input_fn("Choose report type: ").strip()
                if report_choice == "1":
                    report = service.student_report(
                        prompt_required("Student ID: ", input_fn)
                    )
                    output_fn(report.format_text())
                elif report_choice == "2":
                    output_fn(service.class_report().format_text())
                else:
                    output_fn("[ERROR] Choose 1 or 2.")
            elif choice == "10":
                student_id = prompt_required("Student ID to export: ", input_fn)
                path = service.export_student_report(student_id)
                output_fn("[SUCCESS] Report exported to {}.".format(path))
            elif choice == "11":
                output_fn("Goodbye.")
                return
            else:
                output_fn("[ERROR] Enter a menu number from 1 to 11.")
        except AcademicSystemError as exc:
            output_fn("[ERROR] {}".format(exc))
        except (EOFError, KeyboardInterrupt):
            output_fn("\nGoodbye.")
            return


def main():
    try:
        run()
    except AcademicSystemError as exc:
        print("[ERROR] Unable to start: {}".format(exc))


if __name__ == "__main__":
    main()
