
import csv


MISSING_VALUES = {"", "na", "n/a", "null", "none"}


def is_missing(value):
    """
    Check whether a value is missing.
    """

    return value is None or value.strip().lower() in MISSING_VALUES


def analyse_missing_values(file_path):
    """
    Analyse missing values in a CSV dataset.
    """

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        headers = reader.fieldnames

        if not headers:
            raise ValueError("The CSV file has no headers.")

        missing_summary = {}

        for header in headers:
            missing_summary[header] = 0

        total_rows = 0

        for row in reader:

            total_rows += 1

            for header in headers:

                value = row.get(header)

                if is_missing(value):
                    missing_summary[header] += 1

        return {
            "total_records": total_rows,
            "missing_values": sum(missing_summary.values()),
            "missing_by_column": missing_summary
        }


def replace_missing_values(file_path, output_path):
    """
    Replace missing numeric values with the column mean
    and missing categorical values with the column mode.
    """

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        headers = reader.fieldnames

        if not headers:
            raise ValueError("The CSV file has no headers.")

        rows = list(reader)

    for header in headers:

        valid_values = [
            row[header].strip()
            for row in rows
            if not is_missing(row.get(header))
        ]

        if not valid_values:
            continue

        try:
            numbers = [float(value) for value in valid_values]
            replacement = str(sum(numbers) / len(numbers))

        except ValueError:
            replacement = max(
                set(valid_values),
                key=valid_values.count
            )

        for row in rows:
            if is_missing(row.get(header)):
                row[header] = replacement

    with open(output_path, "w", encoding="utf-8", newline="") as file:

        writer = csv.DictWriter(file, fieldnames=headers)

        writer.writeheader()
        writer.writerows(rows)

    return {
        "output_file": output_path,
        "total_records": len(rows),
        "message": "Missing values replaced successfully."
    }


def remove_missing_rows(file_path, output_path):
    """
    Remove records containing one or more missing values.
    """

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        headers = reader.fieldnames

        if not headers:
            raise ValueError("The CSV file has no headers.")

        rows = list(reader)

    # Keep only rows that have no missing values
    cleaned_rows = [
        row for row in rows
        if all(not is_missing(row.get(header)) for header in headers)
    ]

    removed_count = len(rows) - len(cleaned_rows)

    # Save the cleaned dataset
    with open(output_path, "w", encoding="utf-8", newline="") as file:

        writer = csv.DictWriter(file, fieldnames=headers)

        writer.writeheader()
        writer.writerows(cleaned_rows)

    return {
        "original_records": len(rows),
        "remaining_records": len(cleaned_rows),
        "removed_records": removed_count,
        "output_file": output_path,
        "message": "Rows containing missing values removed successfully."
    }


def remove_duplicate_rows(file_path, output_path):
    """
    Remove duplicate records while preserving the first occurrence.
    """

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        headers = reader.fieldnames

        if not headers:
            raise ValueError("The CSV file has no headers.")

        rows = list(reader)

    unique_rows = []
    seen_records = set()

    for row in rows:

        # Create a unique signature for each record
        record_signature = tuple(
            row.get(header) for header in headers
        )

        if record_signature not in seen_records:

            seen_records.add(record_signature)
            unique_rows.append(row)

    removed_count = len(rows) - len(unique_rows)

    # Save the dataset without duplicate records
    with open(output_path, "w", encoding="utf-8", newline="") as file:

        writer = csv.DictWriter(file, fieldnames=headers)

        writer.writeheader()
        writer.writerows(unique_rows)

    return {
        "original_records": len(rows),
        "remaining_records": len(unique_rows),
        "removed_duplicates": removed_count,
        "output_file": output_path,
        "message": "Duplicate records removed successfully."
    }


def standardise_data(file_path, output_path):
    """
    Remove unnecessary spaces and standardise text capitalisation.
    Numeric values are preserved.
    """

    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

        reader = csv.DictReader(file)

        headers = reader.fieldnames

        if not headers:
            raise ValueError("The CSV file has no headers.")

        rows = list(reader)

    for row in rows:

        for header in headers:

            value = row.get(header)

            if value is not None:

                cleaned_value = value.strip()

                # Preserve numeric values
                try:
                    float(cleaned_value)

                except ValueError:
                    cleaned_value = cleaned_value.title()

                row[header] = cleaned_value

    # Save the standardised dataset
    with open(output_path, "w", encoding="utf-8", newline="") as file:

        writer = csv.DictWriter(file, fieldnames=headers)

        writer.writeheader()
        writer.writerows(rows)

    return {
        "total_records": len(rows),
        "output_file": output_path,
        "message": "Data standardised successfully."
    }


def generate_cleaning_summary(original_file, cleaned_file):
    """
    Compare the original and cleaned datasets.
    """

    def analyse_dataset(file_path):

        with open(file_path, "r", encoding="utf-8-sig", newline="") as file:

            reader = csv.DictReader(file)

            headers = reader.fieldnames

            if not headers:
                raise ValueError("The CSV file has no headers.")

            rows = list(reader)

        # Count missing values
        missing_count = 0

        for row in rows:
            for header in headers:
                if is_missing(row.get(header)):
                    missing_count += 1

        # Count duplicate records
        seen_records = set()
        duplicate_count = 0

        for row in rows:

            signature = tuple(row.get(header) for header in headers)

            if signature in seen_records:
                duplicate_count += 1
            else:
                seen_records.add(signature)

        return {
            "total_records": len(rows),
            "total_columns": len(headers),
            "missing_values": missing_count,
            "duplicate_records": duplicate_count
        }

    original = analyse_dataset(original_file)
    cleaned = analyse_dataset(cleaned_file)

    return {
        "original_dataset": original,
        "cleaned_dataset": cleaned,
        "records_removed": (
            original["total_records"] - cleaned["total_records"]
        ),
        "missing_values_removed": (
            original["missing_values"] - cleaned["missing_values"]
        ),
        "duplicates_removed": (
            original["duplicate_records"] - cleaned["duplicate_records"]
        ),
        "message": "Cleaning summary generated successfully."
    }





