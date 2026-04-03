"""Unit tests for gradebook.service.

Run from the project root:
    python -m unittest tests/test_service.py -v
"""

import unittest
import sys
import os

# Make sure the package is importable when running directly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gradebook import service  # noqa: E402


# ── Helpers ───────────────────────────────────────────────────────────────────

def _empty() -> dict:
    """Return a fresh empty gradebook data structure."""
    return {"students": [], "courses": [], "enrollments": []}


def _seeded() -> dict:
    """Return a small pre-populated gradebook for convenience."""
    data = _empty()
    service.add_student(data, "Alice")
    service.add_student(data, "Bob")
    service.add_course(data, "CS101", "Intro to CS")
    service.add_course(data, "MA101", "Calculus I")
    service.enroll(data, 1, "CS101")
    service.enroll(data, 1, "MA101")
    service.enroll(data, 2, "CS101")
    return data


# ── TestAddStudent ────────────────────────────────────────────────────────────

class TestAddStudent(unittest.TestCase):
    """Tests for service.add_student."""

    def test_add_student_returns_correct_id(self):
        """First student should receive ID 1."""
        data = _empty()
        sid = service.add_student(data, "Alice")
        self.assertEqual(sid, 1)

    def test_add_multiple_students_ids_increment(self):
        """IDs should increment with each new student."""
        data = _empty()
        id1 = service.add_student(data, "Alice")
        id2 = service.add_student(data, "Bob")
        id3 = service.add_student(data, "Carol")
        self.assertEqual([id1, id2, id3], [1, 2, 3])

    def test_add_student_stored_correctly(self):
        """Student dict should appear in data['students']."""
        data = _empty()
        service.add_student(data, "Alice")
        self.assertEqual(len(data["students"]), 1)
        self.assertEqual(data["students"][0]["name"], "Alice")

    def test_add_student_empty_name_raises(self):
        """Empty or whitespace-only name must raise ValueError."""
        data = _empty()
        with self.assertRaises(ValueError):
            service.add_student(data, "   ")

    def test_add_student_duplicate_name_raises(self):
        """Adding a student with a name that already exists must raise."""
        data = _empty()
        service.add_student(data, "Alice")
        with self.assertRaises(ValueError):
            service.add_student(data, "Alice")

    def test_add_student_case_insensitive_duplicate(self):
        """Duplicate check should be case-insensitive."""
        data = _empty()
        service.add_student(data, "alice")
        with self.assertRaises(ValueError):
            service.add_student(data, "ALICE")


# ── TestAddCourse ─────────────────────────────────────────────────────────────

class TestAddCourse(unittest.TestCase):
    """Tests for service.add_course."""

    def test_add_course_happy_path(self):
        data = _empty()
        service.add_course(data, "cs101", "Intro to CS")
        self.assertEqual(len(data["courses"]), 1)
        self.assertEqual(data["courses"][0]["code"], "CS101")   # uppercased

    def test_add_course_duplicate_raises(self):
        data = _empty()
        service.add_course(data, "CS101", "Intro to CS")
        with self.assertRaises(ValueError):
            service.add_course(data, "CS101", "Another Title")

    def test_add_course_empty_code_raises(self):
        data = _empty()
        with self.assertRaises(ValueError):
            service.add_course(data, "", "Title")

    def test_add_course_empty_title_raises(self):
        data = _empty()
        with self.assertRaises(ValueError):
            service.add_course(data, "CS101", "")


# ── TestEnroll ────────────────────────────────────────────────────────────────

class TestEnroll(unittest.TestCase):
    """Tests for service.enroll."""

    def test_enroll_happy_path(self):
        data = _empty()
        service.add_student(data, "Alice")
        service.add_course(data, "CS101", "Intro to CS")
        service.enroll(data, 1, "CS101")
        self.assertEqual(len(data["enrollments"]), 1)

    def test_enroll_unknown_student_raises(self):
        data = _empty()
        service.add_course(data, "CS101", "Intro to CS")
        with self.assertRaises(ValueError):
            service.enroll(data, 99, "CS101")

    def test_enroll_unknown_course_raises(self):
        data = _empty()
        service.add_student(data, "Alice")
        with self.assertRaises(ValueError):
            service.enroll(data, 1, "GHOST")

    def test_enroll_duplicate_raises(self):
        data = _empty()
        service.add_student(data, "Alice")
        service.add_course(data, "CS101", "Intro to CS")
        service.enroll(data, 1, "CS101")
        with self.assertRaises(ValueError):
            service.enroll(data, 1, "CS101")


# ── TestAddGrade ──────────────────────────────────────────────────────────────

class TestAddGrade(unittest.TestCase):
    """Tests for service.add_grade."""

    def _setup(self) -> dict:
        data = _empty()
        service.add_student(data, "Alice")
        service.add_course(data, "CS101", "Intro to CS")
        service.enroll(data, 1, "CS101")
        return data

    def test_add_grade_happy_path(self):
        """Grade should be stored as float in the enrollment."""
        data = self._setup()
        service.add_grade(data, 1, "CS101", 90)
        self.assertIn(90.0, data["enrollments"][0]["grades"])

    def test_add_grade_string_input_parsed(self):
        """String grade values must be accepted and parsed."""
        data = self._setup()
        service.add_grade(data, 1, "CS101", "85.5")
        self.assertIn(85.5, data["enrollments"][0]["grades"])

    def test_add_grade_above_100_raises(self):
        data = self._setup()
        with self.assertRaises(ValueError):
            service.add_grade(data, 1, "CS101", 150)

    def test_add_grade_below_0_raises(self):
        data = self._setup()
        with self.assertRaises(ValueError):
            service.add_grade(data, 1, "CS101", -5)

    def test_add_grade_non_numeric_raises(self):
        data = self._setup()
        with self.assertRaises(ValueError):
            service.add_grade(data, 1, "CS101", "excellent")

    def test_add_grade_not_enrolled_raises(self):
        """Grade addition for a non-enrollment must raise ValueError."""
        data = _empty()
        service.add_student(data, "Bob")
        service.add_course(data, "MA101", "Calculus")
        # Bob not enrolled in MA101
        with self.assertRaises(ValueError):
            service.add_grade(data, 1, "MA101", 80)

    def test_add_multiple_grades(self):
        data = self._setup()
        for g in [70, 80, 90]:
            service.add_grade(data, 1, "CS101", g)
        self.assertEqual(data["enrollments"][0]["grades"], [70.0, 80.0, 90.0])


# ── TestComputeAverage ────────────────────────────────────────────────────────

class TestComputeAverage(unittest.TestCase):
    """Tests for service.compute_average."""

    def _setup_with_grades(self) -> dict:
        data = _empty()
        service.add_student(data, "Alice")
        service.add_course(data, "CS101", "Intro to CS")
        service.enroll(data, 1, "CS101")
        for g in [80, 90, 100]:
            service.add_grade(data, 1, "CS101", g)
        return data

    def test_compute_average_happy_path(self):
        """Mean of [80, 90, 100] should be 90.0."""
        data = self._setup_with_grades()
        avg = service.compute_average(data, 1, "CS101")
        self.assertAlmostEqual(avg, 90.0)

    def test_compute_average_single_grade(self):
        data = _empty()
        service.add_student(data, "Alice")
        service.add_course(data, "CS101", "Intro to CS")
        service.enroll(data, 1, "CS101")
        service.add_grade(data, 1, "CS101", 77)
        avg = service.compute_average(data, 1, "CS101")
        self.assertAlmostEqual(avg, 77.0)

    def test_compute_average_no_grades_raises(self):
        """compute_average must raise if no grades have been added."""
        data = _empty()
        service.add_student(data, "Bob")
        service.add_course(data, "CS101", "Intro to CS")
        service.enroll(data, 1, "CS101")
        with self.assertRaises(ValueError):
            service.compute_average(data, 1, "CS101")

    def test_compute_average_not_enrolled_raises(self):
        data = _empty()
        service.add_student(data, "Carol")
        service.add_course(data, "CS101", "Intro to CS")
        with self.assertRaises(ValueError):
            service.compute_average(data, 1, "CS101")


# ── TestComputeGpa ────────────────────────────────────────────────────────────

class TestComputeGpa(unittest.TestCase):
    """Tests for service.compute_gpa."""

    def test_compute_gpa_two_courses(self):
        """GPA should be the mean of the two course averages."""
        data = _empty()
        service.add_student(data, "Alice")
        service.add_course(data, "CS101", "Intro to CS")
        service.add_course(data, "MA101", "Calculus I")
        service.enroll(data, 1, "CS101")
        service.enroll(data, 1, "MA101")
        service.add_grade(data, 1, "CS101", 90)   # avg = 90
        service.add_grade(data, 1, "MA101", 80)   # avg = 80
        gpa = service.compute_gpa(data, 1)
        self.assertAlmostEqual(gpa, 85.0)

    def test_compute_gpa_no_graded_enrollments_raises(self):
        data = _empty()
        service.add_student(data, "Alice")
        with self.assertRaises(ValueError):
            service.compute_gpa(data, 1)

    def test_compute_gpa_unknown_student_raises(self):
        data = _empty()
        with self.assertRaises(ValueError):
            service.compute_gpa(data, 999)


# ── TestListFunctions ─────────────────────────────────────────────────────────

class TestListFunctions(unittest.TestCase):
    """Tests for list_students, list_courses, list_enrollments."""

    def test_list_students_sorted_by_name(self):
        data = _empty()
        service.add_student(data, "Zara")
        service.add_student(data, "Alice")
        service.add_student(data, "Mike")
        result = service.list_students(data, sort="name")
        names = [s["name"] for s in result]
        self.assertEqual(names, sorted(names, key=str.lower))

    def test_list_courses_sorted_by_code(self):
        data = _empty()
        service.add_course(data, "PH101", "Physics")
        service.add_course(data, "CS101", "Intro to CS")
        service.add_course(data, "MA101", "Calculus")
        result = service.list_courses(data, sort="code")
        codes = [c["code"] for c in result]
        self.assertEqual(codes, sorted(codes))

    def test_list_enrollments_includes_names(self):
        data = _seeded()
        enrollments = service.list_enrollments(data)
        for e in enrollments:
            self.assertIn("student_name", e)
            self.assertIn("course_title", e)


if __name__ == "__main__":
    unittest.main(verbosity=2)
