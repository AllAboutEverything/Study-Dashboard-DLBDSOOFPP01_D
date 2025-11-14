import reflex as rx
from typing import TypedDict, Literal
import json
import logging

CourseStatus = Literal["Passed", "In Progress", "Failed"]
COURSES_FILE = "courses.json"


class Course(TypedDict):
    id: int
    name: str
    semester: int
    lecturer: str
    ects: int
    grade: float | None
    status: CourseStatus


class StudyState(rx.State):
    courses: list[Course] = []
    show_add_modal: bool = False
    filter_status: str = "All"
    search_query: str = ""
    target_gpa: float = 2.0
    target_duration_semesters: int = 6
    total_degree_ects: int = 180

    def _save_courses(self):
        """Helper method to save courses to the JSON file."""
        try:
            with open(COURSES_FILE, "w") as f:
                json.dump(self.courses, f, indent=4)
        except Exception as e:
            logging.exception(f"Error saving courses: {e}")

    def _load_courses(self):
        """Helper method to load courses from the JSON file."""
        try:
            with open(COURSES_FILE, "r") as f:
                self.courses = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logging.exception(f"Error loading courses: {e}")
            self.courses = []

    @rx.var
    def total_ects(self) -> int:
        """Calculates the total ECTS points from passed courses."""
        return sum(
            (course["ects"] for course in self.courses if course["status"] == "Passed")
        )

    @rx.var
    def completed_courses(self) -> int:
        """Counts the number of completed (passed) courses."""
        return sum((1 for course in self.courses if course["status"] == "Passed"))

    @rx.var
    def average_grade(self) -> float:
        """Calculates the weighted average grade of passed courses."""
        passed_courses = [
            course
            for course in self.courses
            if course["status"] == "Passed" and course["grade"] is not None
        ]
        if not passed_courses:
            return 0.0
        total_grade_points = sum((c["grade"] * c["ects"] for c in passed_courses))
        total_ects_points = sum((c["ects"] for c in passed_courses))
        return (
            round(total_grade_points / total_ects_points, 2)
            if total_ects_points > 0
            else 0.0
        )

    @rx.var
    def ects_progress_percent(self) -> int:
        if self.total_degree_ects == 0:
            return 0
        return int(self.total_ects / self.total_degree_ects * 100)

    @rx.var
    def study_pace_percent(self) -> int:
        """Calculates the study pace as a percentage of the target pace."""
        if not self.courses or self.target_duration_semesters == 0:
            return 0
        highest_semester = max(
            (course["semester"] for course in self.courses), default=0
        )
        if highest_semester == 0:
            return 0
        ects_per_semester_target = (
            self.total_degree_ects / self.target_duration_semesters
        )
        target_ects_for_current_progress = highest_semester * ects_per_semester_target
        if target_ects_for_current_progress == 0:
            return 100
        return int(self.total_ects / target_ects_for_current_progress * 100)

    @rx.var
    def filtered_courses(self) -> list[Course]:
        """Filters courses based on the current search query and status filter."""

        @rx.event
        def check_status(course: Course) -> bool:
            return self.filter_status == "All" or course["status"] == self.filter_status

        @rx.event
        def check_search(course: Course) -> bool:
            return (
                self.search_query.lower() in course["name"].lower()
                or self.search_query.lower() in course["lecturer"].lower()
            )

        return [
            course
            for course in self.courses
            if check_status(course) and check_search(course)
        ]

    @rx.event
    def on_load(self):
        """Event handler to load courses when the page loads."""
        self._load_courses()

    @rx.event
    def toggle_add_modal(self):
        """Toggles the visibility of the add course modal."""
        self.show_add_modal = not self.show_add_modal

    @rx.event
    def add_course(self, form_data: dict):
        """Adds a new course to the list and saves to file."""
        grade = float(form_data["grade"]) if form_data["grade"] else None
        status: CourseStatus = "In Progress"
        if grade is not None:
            status = "Passed" if grade <= 4.0 else "Failed"
        new_id = max((c["id"] for c in self.courses), default=0) + 1
        new_course: Course = {
            "id": new_id,
            "name": form_data["name"],
            "semester": int(form_data["semester"]),
            "lecturer": form_data["lecturer"],
            "ects": int(form_data["ects"]),
            "grade": grade,
            "status": status,
        }
        self.courses.append(new_course)
        self._save_courses()
        self.show_add_modal = False

    @rx.event
    def delete_course(self, course_id: int):
        """Deletes a course by its ID and saves the updated list to file."""
        self.courses = [c for c in self.courses if c["id"] != course_id]
        self._save_courses()