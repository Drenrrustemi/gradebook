"""Seed script — populates data/gradebook.json with sample data.

Run from the project root:
    python scripts/seed.py
"""

import os
import sys

# Allow running from any working directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import logging

from gradebook.storage import save_data
from gradebook import service

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("seed")

DATA_PATH = "data/gradebook.json"


def seed() -> None:
    """Create sample students, courses, enrollments, and grades."""
    data: dict = {"students": [], "courses": [], "enrollments": []}

    # ── Students ──────────────────────────────────────────────────────────────
    alice_id = service.add_student(data, "Alice Johnson")
    bob_id   = service.add_student(data, "Bob Smith")
    carol_id = service.add_student(data, "Carol White")

    # ── Courses ───────────────────────────────────────────────────────────────
    service.add_course(data, "CS101", "Intro to Computer Science")
    service.add_course(data, "MA101", "Calculus I")
    service.add_course(data, "PH101", "Physics I")

    # ── Enrollments ───────────────────────────────────────────────────────────
    service.enroll(data, alice_id, "CS101")
    service.enroll(data, alice_id, "MA101")
    service.enroll(data, bob_id,   "CS101")
    service.enroll(data, bob_id,   "PH101")
    service.enroll(data, carol_id, "MA101")
    service.enroll(data, carol_id, "PH101")

    # ── Grades ────────────────────────────────────────────────────────────────
    for g in [88, 92, 95]:
        service.add_grade(data, alice_id, "CS101", g)
    for g in [75, 80]:
        service.add_grade(data, alice_id, "MA101", g)

    for g in [70, 65, 78]:
        service.add_grade(data, bob_id, "CS101", g)
    for g in [85, 90]:
        service.add_grade(data, bob_id, "PH101", g)

    for g in [92, 96, 100]:
        service.add_grade(data, carol_id, "MA101", g)
    for g in [88, 91]:
        service.add_grade(data, carol_id, "PH101", g)

    # ── Persist ───────────────────────────────────────────────────────────────
    save_data(data, DATA_PATH)

    print("✅ Seed complete!")
    print(f"   Students    : {len(data['students'])}")
    print(f"   Courses     : {len(data['courses'])}")
    print(f"   Enrollments : {len(data['enrollments'])}")
    print(f"   Saved to    : {DATA_PATH}")


if __name__ == "__main__":
    seed()
