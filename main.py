"""CLI entry point for the Gradebook application.

Usage examples
--------------
    python main.py add-student --name "Alice Johnson"
    python main.py add-course --code CS101 --title "Intro to CS"
    python main.py enroll --student-id 1 --course CS101
    python main.py add-grade --student-id 1 --course CS101 --grade 95
    python main.py list students --sort name
    python main.py list courses --sort code
    python main.py list enrollments
    python main.py avg --student-id 1 --course CS101
    python main.py gpa --student-id 1
"""

import argparse
import logging
import os
import sys

# ── Logging setup (before any package imports) ────────────────────────────────
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.FileHandler("logs/app.log", encoding="utf-8")],
)
logger = logging.getLogger("main")

from gradebook.storage import load_data, save_data  # noqa: E402
from gradebook import service                        # noqa: E402
from gradebook.utils import format_average, letter_grade  # noqa: E402

DATA_PATH = "data/gradebook.json"


# ── Parser ────────────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    """Construct and return the top-level argument parser."""
    parser = argparse.ArgumentParser(
        prog="gradebook",
        description="📚 Gradebook CLI — manage students, courses, and grades.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = parser.add_subparsers(dest="command", metavar="<command>")
    sub.required = True

    # ── add-student ──────────────────────────────────────────────────────────
    p_add_student = sub.add_parser("add-student", help="Add a new student")
    p_add_student.add_argument("--name", required=True, help="Student's full name")

    # ── add-course ───────────────────────────────────────────────────────────
    p_add_course = sub.add_parser("add-course", help="Add a new course")
    p_add_course.add_argument("--code", required=True, help="Course code, e.g. CS101")
    p_add_course.add_argument("--title", required=True, help="Course title")

    # ── enroll ───────────────────────────────────────────────────────────────
    p_enroll = sub.add_parser("enroll", help="Enroll a student in a course")
    p_enroll.add_argument(
        "--student-id", required=True, type=int, dest="student_id",
        help="Student ID"
    )
    p_enroll.add_argument("--course", required=True, help="Course code")

    # ── add-grade ────────────────────────────────────────────────────────────
    p_grade = sub.add_parser("add-grade", help="Record a grade for a student")
    p_grade.add_argument(
        "--student-id", required=True, type=int, dest="student_id",
        help="Student ID"
    )
    p_grade.add_argument("--course", required=True, help="Course code")
    p_grade.add_argument("--grade", required=True, help="Numeric grade (0-100)")

    # ── list ─────────────────────────────────────────────────────────────────
    p_list = sub.add_parser(
        "list", help="List students, courses, or enrollments"
    )
    p_list.add_argument(
        "entity",
        choices=["students", "courses", "enrollments"],
        help="What to list",
    )
    p_list.add_argument(
        "--sort", default=None,
        help=(
            "Sort key — students: 'name' or 'id'; "
            "courses: 'code' or 'title'"
        ),
    )

    # ── avg ──────────────────────────────────────────────────────────────────
    p_avg = sub.add_parser(
        "avg", help="Show average grade for a student in one course"
    )
    p_avg.add_argument(
        "--student-id", required=True, type=int, dest="student_id",
        help="Student ID"
    )
    p_avg.add_argument("--course", required=True, help="Course code")

    # ── gpa ──────────────────────────────────────────────────────────────────
    p_gpa = sub.add_parser("gpa", help="Show overall GPA for a student")
    p_gpa.add_argument(
        "--student-id", required=True, type=int, dest="student_id",
        help="Student ID"
    )

    return parser


# ── Command handlers ──────────────────────────────────────────────────────────

def cmd_add_student(args: argparse.Namespace, data: dict) -> None:
    """Handle the add-student subcommand."""
    try:
        student_id = service.add_student(data, args.name)
        save_data(data, DATA_PATH)
        print(f"✅ Student '{args.name}' added successfully (ID: {student_id}).")
    except ValueError as exc:
        logger.error("add-student failed: %s", exc)
        print(f"❌ Error: {exc}")
        sys.exit(1)


def cmd_add_course(args: argparse.Namespace, data: dict) -> None:
    """Handle the add-course subcommand."""
    try:
        service.add_course(data, args.code, args.title)
        save_data(data, DATA_PATH)
        print(f"✅ Course '{args.code.upper()}' — \"{args.title}\" added.")
    except ValueError as exc:
        logger.error("add-course failed: %s", exc)
        print(f"❌ Error: {exc}")
        sys.exit(1)


def cmd_enroll(args: argparse.Namespace, data: dict) -> None:
    """Handle the enroll subcommand."""
    try:
        service.enroll(data, args.student_id, args.course)
        save_data(data, DATA_PATH)
        print(
            f"✅ Student {args.student_id} enrolled in "
            f"'{args.course.upper()}'."
        )
    except ValueError as exc:
        logger.error("enroll failed: %s", exc)
        print(f"❌ Error: {exc}")
        sys.exit(1)


def cmd_add_grade(args: argparse.Namespace, data: dict) -> None:
    """Handle the add-grade subcommand."""
    try:
        service.add_grade(data, args.student_id, args.course, args.grade)
        save_data(data, DATA_PATH)
        print(
            f"✅ Grade {args.grade} recorded for student {args.student_id} "
            f"in '{args.course.upper()}'."
        )
    except ValueError as exc:
        logger.error("add-grade failed: %s", exc)
        print(f"❌ Error: {exc}")
        sys.exit(1)


def cmd_list(args: argparse.Namespace, data: dict) -> None:
    """Handle the list subcommand."""
    if args.entity == "students":
        students = service.list_students(data, sort=args.sort)
        if not students:
            print("No students found.")
            return
        print(f"\n{'ID':<6} {'Name'}")
        print("─" * 35)
        for s in students:
            print(f"{s['id']:<6} {s['name']}")
        print(f"\n  Total: {len(students)} student(s)")

    elif args.entity == "courses":
        courses = service.list_courses(data, sort=args.sort)
        if not courses:
            print("No courses found.")
            return
        print(f"\n{'Code':<12} {'Title'}")
        print("─" * 45)
        for c in courses:
            print(f"{c['code']:<12} {c['title']}")
        print(f"\n  Total: {len(courses)} course(s)")

    elif args.entity == "enrollments":
        enrollments = service.list_enrollments(data)
        if not enrollments:
            print("No enrollments found.")
            return
        print(
            f"\n{'Student':<25} {'Course':<10} "
            f"{'Grades':>8}  {'Avg':>7}  {'Grade'}"
        )
        print("─" * 65)
        for e in enrollments:
            if e["grades"]:
                avg = sum(e["grades"]) / len(e["grades"])
                avg_str = format_average(avg)
                ltr = letter_grade(avg)
            else:
                avg_str = "N/A"
                ltr = "—"
            print(
                f"{e['student_name']:<25} {e['course_code']:<10} "
                f"{len(e['grades']):>8}  {avg_str:>7}  {ltr}"
            )
        print(f"\n  Total: {len(enrollments)} enrollment(s)")


def cmd_avg(args: argparse.Namespace, data: dict) -> None:
    """Handle the avg subcommand."""
    try:
        avg = service.compute_average(data, args.student_id, args.course)
        ltr = letter_grade(avg)
        print(
            f"📊 Average for student {args.student_id} in "
            f"'{args.course.upper()}': {format_average(avg)} ({ltr})"
        )
    except ValueError as exc:
        logger.error("avg failed: %s", exc)
        print(f"❌ Error: {exc}")
        sys.exit(1)


def cmd_gpa(args: argparse.Namespace, data: dict) -> None:
    """Handle the gpa subcommand."""
    try:
        gpa = service.compute_gpa(data, args.student_id)
        ltr = letter_grade(gpa)
        print(
            f"🎓 GPA for student {args.student_id}: "
            f"{format_average(gpa)} ({ltr})"
        )
    except ValueError as exc:
        logger.error("gpa failed: %s", exc)
        print(f"❌ Error: {exc}")
        sys.exit(1)


# ── Dispatch table ────────────────────────────────────────────────────────────

_COMMANDS = {
    "add-student": cmd_add_student,
    "add-course":  cmd_add_course,
    "enroll":      cmd_enroll,
    "add-grade":   cmd_add_grade,
    "list":        cmd_list,
    "avg":         cmd_avg,
    "gpa":         cmd_gpa,
}


def main() -> None:
    """Parse arguments and dispatch to the appropriate handler."""
    parser = build_parser()
    args = parser.parse_args()
    data = load_data(DATA_PATH)
    handler = _COMMANDS.get(args.command)
    if handler:
        handler(args, data)


if __name__ == "__main__":
    main()
