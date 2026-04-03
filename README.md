# Gradebook CLI

A command-line gradebook application built in Python using classes, file I/O, `argparse`, validation, and JSON storage.

---

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

No third-party packages are required for this project.

---

## Seed sample data

Run the seed script to create sample students, courses, enrollments, and grades:

```bash
python3 scripts/seed.py
```

Expected output:

```
✅ Seed complete!
   Students    : 3
   Courses     : 3
   Enrollments : 6
   Saved to    : data/gradebook.json
```

---

## Usage

All commands are run from the project root:

```bash
python3 main.py <command> [options]
```

### Add a student

```bash
python3 main.py add-student --name "Diana Prince"
```

Expected output:

```
✅ Student 'Diana Prince' added successfully (ID: 4).
```

### Add a course

```bash
python3 main.py add-course --code CS201 --title "Data Structures"
```

Expected output:

```
✅ Course 'CS201' — "Data Structures" added.
```

### Enroll a student in a course

```bash
python3 main.py enroll --student-id 1 --course CS101
```

Expected output:

```
✅ Student 1 enrolled in 'CS101'.
```

### Add a grade

```bash
python3 main.py add-grade --student-id 1 --course CS101 --grade 95
```

Expected output:

```
✅ Grade 95 recorded for student 1 in 'CS101'.
```

### List students

```bash
python3 main.py list students
python3 main.py list students --sort name
python3 main.py list students --sort id
```

Expected output:

```
ID     Name
───────────────────────────────────
1      Alice Johnson
2      Bob Smith
3      Carol White

  Total: 3 student(s)
```

### List courses

```bash
python3 main.py list courses
python3 main.py list courses --sort code
python3 main.py list courses --sort title
```

Expected output:

```
Code         Title
─────────────────────────────────────────────
CS101        Intro to Computer Science
MA101        Calculus I
PH101        Physics I

  Total: 3 course(s)
```

### List enrollments

```bash
python3 main.py list enrollments
```

Expected output:

```
Student                   Course       Grades      Avg  Grade
─────────────────────────────────────────────────────────────────
Alice Johnson             CS101             3    91.67  A
Alice Johnson             MA101             2    77.50  C
Bob Smith                 CS101             3    71.00  C
Bob Smith                 PH101             2    87.50  B
Carol White               MA101             3    96.00  A
Carol White               PH101             2    89.50  B

  Total: 6 enrollment(s)
```

### Compute average for one course

```bash
python3 main.py avg --student-id 1 --course CS101
```

Expected output:

```
📊 Average for student 1 in 'CS101': 91.67 (A)
```

### Compute GPA

```bash
python3 main.py gpa --student-id 1
```

Expected output:

```
🎓 GPA for student 1: 84.58 (B)
```

---

## Design decisions & limitations

### Design decisions

- I used JSON for storage because it was the easiest way for me to save and read the data without needing to learn a database first.
- I kept the main logic inside service.py so the code would be easier to organize and test.
- I put grade validation in utils.py so I would not repeat the same checks in multiple places.
- I used relative imports inside the package because that matched the project structure better and helped me understand how Python packages work.

### Limitations

- Data is stored in a local JSON file, so it is not suitable for multiple users writing at the same time.
- GPA is a simple mean on a 0–100 scale, not a 4.0 university GPA scale.
- There are no update or delete commands.
- Student uniqueness is based on name, which is not ideal in a real-world system.