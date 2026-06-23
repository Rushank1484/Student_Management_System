import argparse
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "students.json"


class Student:
    def __init__(self, student_id: str, name: str, grade: str):
        self.id = str(student_id).strip()
        self.name = str(name).strip()
        self.grade = str(grade).strip()

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "grade": self.grade,
        }

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            student_id=data.get("id", ""),
            name=data.get("name", ""),
            grade=data.get("grade", ""),
        )


class StudentManager:
    def __init__(self, filename: Path = DATA_FILE):
        self.filename = filename
        self.students = self._load_students()

    def _load_students(self) -> list[Student]:
        if not self.filename.exists():
            self.filename.write_text("[]", encoding="utf-8")
            return []

        try:
            content = json.loads(self.filename.read_text(encoding="utf-8"))
            return [Student.from_dict(item) for item in content if isinstance(item, dict)]
        except json.JSONDecodeError:
            print(f"Warning: Could not decode {self.filename}. Resetting file.")
            self.filename.write_text("[]", encoding="utf-8")
            return []

    def _save_students(self) -> None:
        with self.filename.open("w", encoding="utf-8") as file:
            json.dump([student.to_dict() for student in self.students], file, indent=2)

    def list_students(self) -> list[Student]:
        return sorted(self.students, key=lambda item: item.id)

    def find_student(self, student_id: str) -> Student | None:
        student_id = student_id.strip()
        return next((student for student in self.students if student.id == student_id), None)

    def add_student(self, student: Student) -> None:
        if self.find_student(student.id):
            raise ValueError(f"Student ID '{student.id}' already exists.")
        self.students.append(student)
        self._save_students()

    def update_student(self, student_id: str, name: str | None = None, grade: str | None = None) -> None:
        student = self.find_student(student_id)
        if not student:
            raise ValueError(f"Student ID '{student_id}' not found.")
        if name is not None:
            student.name = name.strip()
        if grade is not None:
            student.grade = grade.strip()
        self._save_students()

    def delete_student(self, student_id: str) -> None:
        student = self.find_student(student_id)
        if not student:
            raise ValueError(f"Student ID '{student_id}' not found.")
        self.students.remove(student)
        self._save_students()

    def format_students(self) -> str:
        rows = self.list_students()
        if not rows:
            return "No student records found."

        columns = ["ID", "Name", "Grade"]
        widths = [max(len(student.id) for student in rows), max(len(student.name) for student in rows), max(len(student.grade) for student in rows)]
        widths = [max(width, len(col)) for width, col in zip(widths, columns)]

        header = " | ".join(col.ljust(width) for col, width in zip(columns, widths))
        divider = "-+-".join("-" * width for width in widths)
        lines = [header, divider]

        for student in rows:
            lines.append(" | ".join(value.ljust(width) for value, width in zip([student.id, student.name, student.grade], widths)))

        return "\n".join(lines)


def clear_console() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def prompt_non_empty(label: str) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print("Please enter a value.")


def run_cli() -> None:
    manager = StudentManager()

    menu = (
        "\nStudent Management CLI\n"
        "1. Add student\n"
        "2. Update student\n"
        "3. Delete student\n"
        "4. List students\n"
        "5. Exit\n"
    )

    while True:
        print(menu)
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            student_id = prompt_non_empty("Student ID")
            name = prompt_non_empty("Name")
            grade = prompt_non_empty("Grade")
            try:
                manager.add_student(Student(student_id, name, grade))
                print("Student added successfully.")
            except ValueError as error:
                print(f"Error: {error}")

        elif choice == "2":
            student_id = prompt_non_empty("Student ID to update")
            student = manager.find_student(student_id)
            if not student:
                print(f"Student ID '{student_id}' not found.")
                continue

            print(f"Current name: {student.name}")
            print(f"Current grade: {student.grade}")
            name = input("New name (leave blank to keep current): ").strip() or student.name
            grade = input("New grade (leave blank to keep current): ").strip() or student.grade
            try:
                manager.update_student(student_id, name=name, grade=grade)
                print("Student updated successfully.")
            except ValueError as error:
                print(f"Error: {error}")

        elif choice == "3":
            student_id = prompt_non_empty("Student ID to delete")
            try:
                manager.delete_student(student_id)
                print("Student deleted successfully.")
            except ValueError as error:
                print(f"Error: {error}")

        elif choice == "4":
            print("\n" + manager.format_students())

        elif choice == "5":
            print("Goodbye.")
            break

        else:
            print("Invalid option. Please choose 1-5.")


def run_web_server(port: int = 8000) -> None:
    web_root = Path(__file__).resolve().parent
    os.chdir(web_root)

    handler = SimpleHTTPRequestHandler
    server = ThreadingHTTPServer(("", port), handler)
    print(f"Serving student dashboard at http://localhost:{port}/web/index.html")
    print("Use the CLI to edit records and refresh the browser to see updates.")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Student Management System")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--web", action="store_true", help="Start the browser dashboard server")
    group.add_argument("--cli", action="store_true", help="Run the console application")
    parser.add_argument("--port", type=int, default=8000, help="Port to use for the web dashboard")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.web:
        run_web_server(args.port)
    else:
        run_cli()


if __name__ == "__main__":
    main()
