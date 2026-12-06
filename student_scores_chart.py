#!/usr/bin/env python3
"""Fetch subject scores, calculate averages and totals, and create bar charts."""

import argparse
import json
import math
import sys
from html import escape
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen


API_URL = "https://api.slingacademy.com/v1/sample-data/files/student-scores.json"
SUBJECTS = {
    "Math": "math_score",
    "History": "history_score",
    "Physics": "physics_score",
    "Chemistry": "chemistry_score",
    "Biology": "biology_score",
    "English": "english_score",
    "Geography": "geography_score",
}


def fetch_students(api_url: str) -> list[dict]:
    request = Request(
        api_url,
        headers={"Accept": "application/json", "User-Agent": "StudentScoreAssignment/1.0"},
    )
    try:
        with urlopen(request, timeout=30) as response:
            students = json.load(response)
    except (URLError, TimeoutError, json.JSONDecodeError) as error:
        raise RuntimeError(f"Could not retrieve valid student data: {error}") from error

    if not isinstance(students, list) or any(not isinstance(row, dict) for row in students):
        raise ValueError("The student scores API must return a JSON list of student records.")
    if not students:
        raise ValueError("The student scores API returned no records.")
    return students


def calculate_metrics(students: list[dict]) -> tuple[dict[str, float], list[int]]:
    subject_totals = dict.fromkeys(SUBJECTS, 0.0)
    student_totals: list[float] = []
    seen_ids: set[int] = set()

    for row_number, student in enumerate(students, start=1):
        student_id = student.get("id")
        if isinstance(student_id, bool) or not isinstance(student_id, int) or student_id in seen_ids:
            raise ValueError(f"Student record {row_number} has a missing or duplicate ID.")
        if not student.get("first_name") or not student.get("last_name"):
            raise ValueError(f"Student ID {student_id} has a missing first or last name.")
        seen_ids.add(student_id)

        total = 0
        for subject, column in SUBJECTS.items():
            score = student.get(column)
            if (
                isinstance(score, bool)
                or not isinstance(score, (int, float))
                or not math.isfinite(score)
                or not 0 <= score <= 100
            ):
                raise ValueError(
                    f"Student ID {student_id} has an invalid {column}; expected a score from 0 to 100."
                )
            subject_totals[subject] += score
            total += score
        student_totals.append(total)

    subject_averages = {
        subject: total / len(students) for subject, total in subject_totals.items()
    }
    return subject_averages, student_totals


def write_bar_chart(
    values: list[tuple[str, float]],
    output: Path,
    title: str,
    y_axis_label: str,
    max_value: float,
) -> None:
    width = max(680, len(values) * 90 + 100)
    height = 440
    left, top, chart_height = 65, 50, 290
    chart_width = width - left - 25
    slot_width = chart_width / len(values)
    bar_width = min(58, slot_width * 0.65)
    tick_step = max_value / 5

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        "<style>text{font-family:Arial,sans-serif;fill:#222}.grid{stroke:#ddd}.bar{fill:#3977c3}</style>",
        f'<text x="{left}" y="25" font-size="18">{escape(title)}</text>',
        f'<text x="15" y="{top + chart_height / 2}" font-size="12" transform="rotate(-90 15 {top + chart_height / 2})">{escape(y_axis_label)}</text>',
    ]

    for tick in range(6):
        value = tick * tick_step
        y = top + chart_height - (value / max_value) * chart_height
        parts.append(
            f'<line class="grid" x1="{left}" y1="{y:.1f}" x2="{width - 20}" y2="{y:.1f}"/>'
        )
        parts.append(
            f'<text x="{left - 10}" y="{y + 4:.1f}" text-anchor="end" font-size="11">{value:.0f}</text>'
        )

    rotate_labels = len(values) > 8
    for index, (label, value) in enumerate(values):
        x = left + index * slot_width + (slot_width - bar_width) / 2
        bar_height = value / max_value * chart_height
        y = top + chart_height - bar_height
        center = x + bar_width / 2
        parts.append(
            f'<rect class="bar" x="{x:.1f}" y="{y:.1f}" width="{bar_width:.1f}" height="{bar_height:.1f}"/>'
        )
        parts.append(
            f'<text x="{center:.1f}" y="{y - 6:.1f}" text-anchor="middle" font-size="11">{value:.1f}</text>'
        )
        if rotate_labels:
            label_y = top + chart_height + 24
            parts.append(
                f'<text x="{center:.1f}" y="{label_y}" text-anchor="end" font-size="10" '
                f'transform="rotate(-45 {center:.1f} {label_y})">{escape(label)}</text>'
            )
        else:
            parts.append(
                f'<text x="{center:.1f}" y="{top + chart_height + 22}" '
                f'text-anchor="middle" font-size="11">{escape(label)}</text>'
            )

    parts.append("</svg>")
    output.write_text("\n".join(parts), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-url", default=API_URL, help="URL returning student score records as JSON")
    parser.add_argument("--output-dir", default=".", help="Directory for generated SVG charts")
    args = parser.parse_args()

    try:
        students = fetch_students(args.api_url)
        subject_averages, totals = calculate_metrics(students)
        output_dir = Path(args.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        subject_chart = output_dir / "subject_averages.svg"
        total_chart = output_dir / "total_score_distribution.svg"
        write_bar_chart(
            list(subject_averages.items()),
            subject_chart,
            "Average score by subject",
            "Average score (out of 100)",
            100,
        )

        histogram = [0] * 7
        for total in totals:
            histogram[min(int(total // 100), 6)] += 1
        total_average = sum(totals) / len(totals)
        distribution = [
            (f"{index * 100}-{index * 100 + 99}" if index < 6 else "600-700", count)
            for index, count in enumerate(histogram)
        ]
        write_bar_chart(
            distribution,
            total_chart,
            f"Student total marks (average {total_average:.1f} / 700)",
            "Number of students",
            max(1, max(histogram)),
        )
    except (RuntimeError, ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Students processed: {len(students)}")
    print("Average score by subject:")
    for subject, average in subject_averages.items():
        print(f"  {subject}: {average:.2f} / 100")
    print(
        f"Average total marks: {total_average:.2f} / {len(SUBJECTS) * 100}"
    )
    print(f"Charts saved to {subject_chart} and {total_chart}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
