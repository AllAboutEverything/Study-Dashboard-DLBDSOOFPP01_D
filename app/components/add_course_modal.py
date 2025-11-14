import reflex as rx
from app.states.study_state import StudyState

"""
This module defines the modal dialog for adding a new course.
It includes the form fields and submission logic.
"""


def form_field(
    label: str, name: str, placeholder: str, type: str, required: bool = True
) -> rx.Component:
    """Creates a styled form field with a label and input.

    Args:
        label: The text for the form field's label.
        name: The name attribute for the input, used in form submission.
        placeholder: The placeholder text for the input field.
        type: The input type (e.g., 'text', 'number').
        required: Whether the field is mandatory.

    Returns:
        A Reflex component for the form field.
    """
    return rx.el.div(
        rx.el.label(label, class_name="text-sm font-medium text-gray-700"),
        rx.el.input(
            name=name,
            placeholder=placeholder,
            type=type,
            required=required,
            class_name="mt-1 block w-full px-3 py-2 bg-white border border-gray-300 rounded-md text-sm shadow-sm placeholder-gray-400 focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500",
        ),
        class_name="col-span-1",
    )


def add_course_modal() -> rx.Component:
    """Creates the modal dialog component for adding a new course.

    The modal is controlled by the `show_add_modal` state variable.
    Submission of the form triggers the `add_course` event handler.

    Returns:
        A Reflex dialog component.
    """
    return rx.dialog.root(
        rx.dialog.content(
            rx.el.form(
                rx.dialog.title(
                    "Add New Course", class_name="text-lg font-semibold text-gray-900"
                ),
                rx.el.div(
                    form_field(
                        "Course Name", "name", "e.g., Introduction to AI", "text"
                    ),
                    form_field("Lecturer", "lecturer", "e.g., Prof. Turing", "text"),
                    form_field("Semester", "semester", "e.g., 3", "number"),
                    form_field("ECTS", "ects", "e.g., 6", "number"),
                    form_field(
                        "Grade",
                        "grade",
                        "e.g., 1.7 (leave empty if not graded)",
                        "number",
                        required=False,
                    ),
                    class_name="grid grid-cols-2 gap-6 py-6",
                ),
                rx.el.div(
                    rx.dialog.close(
                        rx.el.button(
                            "Cancel",
                            type="button",
                            class_name="w-full justify-center rounded-md border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 shadow-sm hover:bg-gray-50",
                        )
                    ),
                    rx.el.button(
                        "Add Course",
                        type="submit",
                        class_name="w-full justify-center rounded-md border border-transparent bg-blue-600 px-4 py-2 text-sm font-medium text-white shadow-sm hover:bg-blue-700",
                    ),
                    class_name="flex gap-4 pt-4 border-t border-gray-200",
                ),
                on_submit=StudyState.add_course,
                reset_on_submit=True,
            ),
            style={
                "background_color": "white",
                "border_radius": "10px",
                "padding": "20px",
                "width": "500px",
            },
        ),
        open=StudyState.show_add_modal,
        on_open_change=StudyState.set_show_add_modal,
    )