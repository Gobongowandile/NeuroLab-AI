
import csv
import statistics


MISSING_VALUES = {"", "na", "n/a", "null", "none"}


def is_missing(value):
    """Check whether a dataset value is missing."""
    return value is None or value.strip().lower() in MISSING_VALUES


def to_number(value):
    """Convert a value to a number when possible."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def calculate_statistics(numbers):
    """Calculate advanced statistics for numerical data."""

    if not numbers:
        return None

    mean = statistics.mean(numbers)
    minimum = min(numbers)
    maximum = max(numbers)

    variance = statistics.pvariance(numbers)
    standard_deviation = statistics.pstdev(numbers)

    sorted_numbers = sorted(numbers)

    median = statistics.median(sorted_numbers)
    middle = len(sorted_numbers) // 2

    if len(sorted_numbers) % 2 == 0:
        lower_half = sorted_numbers[:middle]
        upper_half = sorted_numbers[middle:]
    else:
        lower_half = sorted_numbers[:middle]
        upper_half = sorted_numbers[middle + 1:]

    if not lower_half or not upper_half:
        return {
            "mean": round(mean, 2),
            "variance": round(variance, 2),
            "standard_deviation": round(standard_deviation, 2),
            "median": round(median, 2),
            "minimum": minimum,
            "maximum": maximum,
            "q1": None,
            "q3": None,
            "iqr": None,
            "lower_boundary": None,
            "upper_boundary": None,
            "outliers": []
        }

    q1 = statistics.median(lower_half)
    q3 = statistics.median(upper_half)

    iqr = q3 - q1

    lower_boundary = q1 - (1.5 * iqr)
    upper_boundary = q3 + (1.5 * iqr)

    outliers = [
        number for number in sorted_numbers
        if number < lower_boundary or number > upper_boundary
    ]

    return {
        "mean": round(mean, 2),
        "variance": round(variance, 2),
        "standard_deviation": round(standard_deviation, 2),
        "median": round(median, 2),
        "minimum": minimum,
        "maximum": maximum,
        "q1": round(q1, 2),
        "q3": round(q3, 2),
        "iqr": round(iqr, 2),
        "lower_boundary": round(lower_boundary, 2),
        "upper_boundary": round(upper_boundary, 2),
        "outliers": outliers
    }


def profile_csv(file_path):
    """Analyse a CSV dataset and generate a profiling report."""

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        columns = reader.fieldnames

        if not columns:
            raise ValueError("The CSV file has no column headers.")

        if len(columns) != len(set(columns)):
            raise ValueError("The CSV file contains duplicate column names.")

        rows = []

        for row in reader:
            if not row or all(
                value is None or value.strip() == ""
                for value in row.values()
            ):
                continue

            if None in row:
                raise ValueError(
                    "A row contains more values than the headers."
                )

            rows.append(row)

    total_rows = len(rows)
    total_columns = len(columns)

    missing_by_column = {}
    column_profiles = {}

    for column in columns:

        values = [row[column] for row in rows]

        valid_values = [
            value for value in values
            if not is_missing(value)
        ]

        missing_count = total_rows - len(valid_values)

        # Data quality: missing values and completeness
        missing_by_column[column] = {
            "missing_count": missing_count,
            "missing_percentage": round(
                (missing_count / total_rows) * 100, 2
            ) if total_rows > 0 else 0,
            "completeness_percentage": round(
                (len(valid_values) / total_rows) * 100, 2
            ) if total_rows > 0 else 0
        }

        numbers = [
            number for value in valid_values
            if (number := to_number(value)) is not None
        ]

        if valid_values and len(numbers) == len(valid_values):

            if len(numbers) == 1:
                column_profiles[column] = {
                    "type": "numeric",
                    "mean": round(numbers[0], 2),
                    "variance": 0.0,
                    "standard_deviation": 0.0,
                    "median": numbers[0],
                    "minimum": numbers[0],
                    "maximum": numbers[0],
                    "q1": None,
                    "q3": None,
                    "iqr": None,
                    "lower_boundary": None,
                    "upper_boundary": None,
                    "outliers": []
                }

            else:
                column_profiles[column] = {
                    "type": "numeric",
                    **calculate_statistics(numbers)
                }

        else:
            column_profiles[column] = {
                "type": "categorical",
                "unique_values": len(set(valid_values))
            }

    
    # Detect duplicate rows and identify their locations
    seen = {}
    duplicate_records = []

    for row_number, row in enumerate(rows, start=1):

        row_signature = tuple(
            row[column] for column in columns
        )

        if row_signature in seen:
            duplicate_records.append({
                "original_row": seen[row_signature],
                "duplicate_row": row_number,
                "record": row
            })
        else:
            seen[row_signature] = row_number

    duplicate_count = len(duplicate_records)

    duplicate_percentage = round(
        (duplicate_count / total_rows) * 100, 2
    ) if total_rows > 0 else 0
        # Generate overall Data Quality Summary

    total_cells = total_rows * total_columns

    missing_total = sum(
        details["missing_count"]
        for details in missing_by_column.values()
    )

    complete_cells = total_cells - missing_total

    completeness_percentage = round(
        (complete_cells / total_cells) * 100, 2
    ) if total_cells > 0 else 0

    data_quality_summary = {
        "total_records": total_rows,
        "total_columns": total_columns,
        "total_cells": total_cells,
        "complete_cells": complete_cells,
        "missing_values": missing_total,
        "completeness_percentage": completeness_percentage,
        "duplicate_rows": duplicate_count,
        "duplicate_percentage": duplicate_percentage
    }


    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "missing_values": missing_total,
"data_quality_summary": data_quality_summary,
        "missing_by_column": missing_by_column,
        "duplicate_rows": duplicate_count,
"duplicate_percentage": duplicate_percentage,
"duplicate_records": duplicate_records,
        "column_profiles": column_profiles
    }
