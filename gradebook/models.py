"""Data models for the gradebook application."""


class Student:
    """Represents a student with a unique ID and name."""

    def __init__(self, student_id: int, name: str):
        """Initialise a Student.

        Args:
            student_id: Unique integer identifier.
            name: Non-empty full name.

        Raises:
            ValueError: If name is empty or not a string.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Student name must be a non-empty string.")
        self.id = student_id
        self.name = name.strip()

    def __str__(self) -> str:
        return f"Student(id={self.id}, name='{self.name}')"

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary."""
        return {"id": self.id, "name": self.name}

    @classmethod
    def from_dict(cls, data: dict) -> "Student":
        """Deserialise from a plain dictionary."""
        return cls(student_id=data["id"], name=data["name"])


class Course:
    """Represents a course with a code and title."""

    def __init__(self, code: str, title: str):
        """Initialise a Course.

        Args:
            code: Non-empty course code (will be uppercased).
            title: Non-empty descriptive title.

        Raises:
            ValueError: If code or title is empty.
        """
        if not isinstance(code, str) or not code.strip():
            raise ValueError("Course code must be a non-empty string.")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Course title must be a non-empty string.")
        self.code = code.strip().upper()
        self.title = title.strip()

    def __str__(self) -> str:
        return f"Course(code='{self.code}', title='{self.title}')"

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary."""
        return {"code": self.code, "title": self.title}

    @classmethod
    def from_dict(cls, data: dict) -> "Course":
        """Deserialise from a plain dictionary."""
        return cls(code=data["code"], title=data["title"])


class Enrollment:
    """Represents a student enrolled in a course, with a list of grades."""

    def __init__(self, student_id: int, course_code: str, grades: list = None):
        """Initialise an Enrollment.

        Args:
            student_id: ID of the enrolled student.
            course_code: Code of the course.
            grades: Optional list of numeric grades (each 0-100).

        Raises:
            ValueError: If any grade is outside 0-100.
        """
        self.student_id = student_id
        self.course_code = course_code.strip().upper()
        self.grades: list = grades if grades is not None else []
        for g in self.grades:
            if not (0 <= g <= 100):
                raise ValueError(f"Grade {g} is out of range (must be 0-100).")

    def __str__(self) -> str:
        return (
            f"Enrollment(student_id={self.student_id}, "
            f"course_code='{self.course_code}', grades={self.grades})"
        )

    def to_dict(self) -> dict:
        """Serialise to a plain dictionary."""
        return {
            "student_id": self.student_id,
            "course_code": self.course_code,
            "grades": self.grades,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Enrollment":
        """Deserialise from a plain dictionary."""
        return cls(
            student_id=data["student_id"],
            course_code=data["course_code"],
            grades=data.get("grades", []),
        )
