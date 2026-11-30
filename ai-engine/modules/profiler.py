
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
                raise ValueError("A row contains more values than the headers.")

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

        missing_by_column[column] = missing_count

        numbers = [
            number for value in valid_values
            if (number := to_number(value)) is not None
        ]

        if valid_values and len(numbers) == len(valid_values):

            column_profiles[column] = {
                "type": "numeric",
                "mean": round(statistics.mean(numbers), 2),
                "median": statistics.median(numbers),
                "minimum": min(numbers),
                "maximum": max(numbers)
            }

        else:

            column_profiles[column] = {
                "type": "categorical",
                "unique_values": len(set(valid_values))
            }

    seen = set()
    duplicate_count = 0

    for row in rows:

        row_signature = tuple(
            row[column] for column in columns
        )

        if row_signature in seen:
            duplicate_count += 1
        else:
            seen.add(row_signature)

    return {
        "total_rows": total_rows,
        "total_columns": total_columns,
        "missing_values": sum(missing_by_column.values()),
        "missing_by_column": missing_by_column,
        "duplicate_rows": duplicate_count,
        "column_profiles": column_profiles
    }
