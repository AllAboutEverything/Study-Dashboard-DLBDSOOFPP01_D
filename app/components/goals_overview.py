import reflex as rx
from app.states.study_state import StudyState

"""
This module defines the 'My Goals' section of the dashboard.
It includes progress bars and cards for tracking academic goals.
"""


def progress_bar(value: rx.Var[int], color_class: str) -> rx.Component:
    """Creates a styled progress bar component.

    Args:
        value: A state variable (0-100) representing the progress percentage.
        color_class: The Tailwind CSS background color class for the progress fill.

    Returns:
        A Reflex component for the progress bar.
    """
    return rx.el.div(
        rx.el.div(
            style={"width": value.to_string() + "%"},
            class_name=f"h-2 rounded-full {color_class}",
        ),
        class_name="w-full bg-gray-200 rounded-full h-2",
    )


def goal_card(
    icon: str,
    title: str,
    description: rx.Var[str],
    progress: rx.Var[int],
    progress_color: str,
) -> rx.Component:
    """Creates a card for displaying a single academic goal.

    Args:
        icon: The name of the lucide-react icon.
        title: The title of the goal.
        description: A Var with the descriptive text for the goal.
        progress: A state variable (0-100) for the progress bar.
        progress_color: The Tailwind color for the progress bar.

    Returns:
        A Reflex component for the goal card.
    """
    return rx.el.div(
        rx.el.div(
            rx.icon(icon, class_name="h-6 w-6 text-gray-500"),
            class_name="p-3 bg-gray-100 rounded-full",
        ),
        rx.el.div(
            rx.el.h3(title, class_name="text-md font-semibold text-gray-800"),
            rx.el.p(description, class_name="text-sm text-gray-500"),
            class_name="mt-2",
        ),
        progress_bar(progress, progress_color),
        class_name="flex flex-col justify-between p-4 bg-white rounded-lg shadow-sm border border-gray-200 space-y-3 h-full",
    )


def goals_overview_component() -> rx.Component:
    """Creates the overview component for all academic goals.

    This includes cards for degree completion, target grade, and study pace.
    It contains the logic for calculating the GPA progress percentage.

    Returns:
        A Reflex component for the entire goals section.
    """
    max_grade = 4.0
    raw_progress = (
        100
        * (max_grade - StudyState.average_grade)
        / (max_grade - StudyState.target_gpa)
    )
    gpa_progress = rx.cond(
        StudyState.average_grade == 0.0,
        0,
        rx.cond(
            StudyState.average_grade <= StudyState.target_gpa,
            100,
            rx.cond(
                raw_progress <= 0,
                0,
                rx.cond(raw_progress >= 100, 100, raw_progress.to(int)),
            ),
        ),
    )
    return rx.el.div(
        rx.el.h2("My Goals", class_name="text-xl font-semibold text-gray-900"),
        rx.el.div(
            goal_card(
                "graduation-cap",
                "Degree Completion",
                f"{StudyState.total_ects} / {StudyState.total_degree_ects} ECTS",
                StudyState.ects_progress_percent,
                "bg-blue-500",
            ),
            goal_card(
                "award",
                "Target Grade",
                f"Current: {StudyState.average_grade.to_string()} (Target: {StudyState.target_gpa.to_string()})",
                gpa_progress,
                "bg-purple-500",
            ),
            goal_card(
                "trending-up",
                "Study Pace",
                f"{StudyState.study_pace_percent}% of target pace",
                StudyState.study_pace_percent,
                "bg-green-500",
            ),
            class_name="grid grid-cols-1 md:grid-cols-3 gap-6 mt-4",
        ),
        class_name="w-full",
    )