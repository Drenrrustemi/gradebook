"""Business logic for the gradebook application.

All functions receive and mutate the in-memory *data* dict produced by
``storage.load_data``.  Callers are responsible for persisting changes via
``storage.save_data`` after each operation.
"""

import logging

# Relative import — demonstrates intra-package imports as required
from .utils import parse_grade

logger = logging.getLogger(__name__)


# ── Internal helpers ──────────────────────────────────────────────────────────

def _next_student_id(data: dict) -> int:
    """Return the next available student ID."""
    return max((s["id"] for s in data["students"]), default=0) + 1


def _find_student(data: dict, student_id: int) -> dict:
    """Return the student dict or raise ValueError."""
    student = next((s for s in data["students"] if s["id"] == student_id), None)
    if student is None:
        raise ValueError(f"Student with ID {student_id} not found.")
    return student


def _find_course(data: dict, course_code: str) -> dict:
    """Return the course dict or raise ValueError."""
    course = next(
        (c for c in data["courses"] if c["code"] == course_code.upper()), None
    )
    if course is None:
        raise ValueError(f"Course '{course_code.upper()}' not found.")
    return course


def _find_enrollment(data: dict, student_id: int, course_code: str) -> dict:
    """Return the enrollment dict or raise ValueError."""
    code = course_code.upper()
    enrollment = next(
        (
            e
            for e in data["enrollments"]
            if e["student_id"] == student_id and e["course_code"] == code
        ),
        None,
    )
    if enrollment is None:
        raise ValueError(
            f"Student {student_id} is not enrolled in '{code}'."
        )
    return enrollment


# ── Public service functions ──────────────────────────────────────────────────

def add_student(data: dict, name: str) -> int:
    """Add a new student to the gradebook.

    Args:
        data: Gradebook data dict.
        name: Student's full name (non-empty).

    Returns:
        int: The newly assigned student ID.

    Raises:
        ValueError: If name is empty or a student with that name already exists.
    """
    name = name.strip()
    if not name:
        raise ValueError("Student name cannot be empty.")
    if any(s["name"].lower() == name.lower() for s in data["students"]):
        raise ValueError(f"A student named '{name}' already exists.")
    student_id = _next_student_id(data)
    data["students"].append({"id": student_id, "name": name})
    logger.info("Added student — id=%d, name='%s'.", student_id, name)
    return student_id


def add_course(data: dict, code: str, title: str) -> None:
    """Add a new course to the gradebook.

    Args:
        data: Gradebook data dict.
        code: Course code (uppercased automatically).
        title: Descriptive course title.

    Raises:
        ValueError: If code/title is empty or the course already exists.
    """
    code = code.strip().upper()
    title = title.strip()
    if not code:
        raise ValueError("Course code cannot be empty.")
    if not title:
        raise ValueError("Course title cannot be empty.")
    if any(c["code"] == code for c in data["courses"]):
        raise ValueError(f"Course '{code}' already exists.")
    data["courses"].append({"code": code, "title": title})
    logger.info("Added course — code='%s', title='%s'.", code, title)


def enroll(data: dict, student_id: int, course_code: str) -> None:
    """Enroll a student in a course.

    Args:
        data: Gradebook data dict.
        student_id: ID of the student to enroll.
        course_code: Code of the course.

    Raises:
        ValueError: If student/course not found, or already enrolled.
    """
    _find_student(data, student_id)          # validates existence
    _find_course(data, course_code)           # validates existence
    code = course_code.strip().upper()
    if any(
        e["student_id"] == student_id and e["course_code"] == code
        for e in data["enrollments"]
    ):
        raise ValueError(
            f"Student {student_id} is already enrolled in '{code}'."
        )
    data["enrollments"].append(
        {"student_id": student_id, "course_code": code, "grades": []}
    )
    logger.info("Enrolled student %d in '%s'.", student_id, code)


def add_grade(data: dict, student_id: int, course_code: str, grade) -> None:
    """Append a grade to a student's enrollment record.

    Args:
        data: Gradebook data dict.
        student_id: ID of the student.
        course_code: Course code.
        grade: Numeric grade (0-100); strings are parsed automatically.

    Raises:
        ValueError: If the student is not enrolled, or the grade is invalid.
    """
    validated = parse_grade(grade)           # raises ValueError if bad
    enrollment = _find_enrollment(data, student_id, course_code)
    enrollment["grades"].append(validated)
    logger.info(
        "Grade %.1f added — student %d, course '%s'.",
        validated, student_id, course_code.upper(),
    )


def list_students(data: dict, sort: str = None) -> list:
    """Return a list of all students, optionally sorted.

    Args:
        data: Gradebook data dict.
        sort: ``'name'`` or ``'id'`` (default: insertion order).

    Returns:
        list[dict]: Shallow-copied list of student dicts.
    """
    students = [s.copy() for s in data["students"]]
    if sort == "name":
        students.sort(key=lambda s: s["name"].lower())
    elif sort == "id":
        students.sort(key=lambda s: s["id"])
    return students


def list_courses(data: dict, sort: str = None) -> list:
    """Return a list of all courses, optionally sorted.

    Args:
        data: Gradebook data dict.
        sort: ``'code'`` or ``'title'`` (default: insertion order).

    Returns:
        list[dict]: Shallow-copied list of course dicts.
    """
    courses = [c.copy() for c in data["courses"]]
    if sort == "code":
        courses.sort(key=lambda c: c["code"])
    elif sort == "title":
        courses.sort(key=lambda c: c["title"].lower())
    return courses


def list_enrollments(data: dict) -> list:
    """Return all enrollments enriched with student name and course title.

    Returns:
        list[dict]: Sorted by student name then course code.  Each item
        contains ``student_id``, ``student_name``, ``course_code``,
        ``course_title``, and ``grades``.
    """
    result = [
        {
            "student_id": e["student_id"],
            "student_name": next(
                (s["name"] for s in data["students"] if s["id"] == e["student_id"]),
                "Unknown",
            ),
            "course_code": e["course_code"],
            "course_title": next(
                (c["title"] for c in data["courses"] if c["code"] == e["course_code"]),
                "Unknown",
            ),
            "grades": e["grades"],
        }
        for e in data["enrollments"]
    ]
    return sorted(result, key=lambda x: (x["student_name"].lower(), x["course_code"]))


def compute_average(data: dict, student_id: int, course_code: str) -> float:
    """Compute the mean grade for a student in one course.

    Args:
        data: Gradebook data dict.
        student_id: Student ID.
        course_code: Course code.

    Returns:
        float: Arithmetic mean of recorded grades.

    Raises:
        ValueError: If not enrolled or no grades have been recorded yet.
    """
    enrollment = _find_enrollment(data, student_id, course_code)
    if not enrollment["grades"]:
        raise ValueError(
            f"No grades recorded for student {student_id} "
            f"in '{course_code.upper()}'."
        )
    return sum(enrollment["grades"]) / len(enrollment["grades"])


def compute_gpa(data: dict, student_id: int) -> float:
    """Compute GPA as the mean of all per-course averages for a student.

    Args:
        data: Gradebook data dict.
        student_id: Student ID.

    Returns:
        float: GPA value (0-100 scale).

    Raises:
        ValueError: If student not found or no graded enrollments exist.
    """
    _find_student(data, student_id)          # validates existence
    graded = [
        e for e in data["enrollments"]
        if e["student_id"] == student_id and e["grades"]
    ]
    if not graded:
        raise ValueError(
            f"Student {student_id} has no graded enrollments yet."
        )
    averages = [sum(e["grades"]) / len(e["grades"]) for e in graded]
    return sum(averages) / len(averages)
