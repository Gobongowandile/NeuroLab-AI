
import os
import tempfile

from flask import Flask, jsonify, request

from modules.profiler import profile_csv
from modules.cleaner import (
    replace_missing_values,
    remove_missing_rows,
    remove_duplicate_rows,
    standardise_data,
    generate_cleaning_summary
)

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024


@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "application": "NeuroLab-AI Python Engine",
        "status": "Running",
        "message": "Python API is working successfully"
    })


@app.route("/api/profile", methods=["GET", "POST"])
def profile():

    # Keep the existing GET functionality.
    if request.method == "GET":

        try:
            report = profile_csv("sample.csv")
            return jsonify(report)

        except (OSError, ValueError) as error:
            return jsonify({"error": str(error)}), 400

    # Receive an uploaded CSV file.
    uploaded_file = request.files.get("file")

    if uploaded_file is None or uploaded_file.filename == "":
        return jsonify({
            "error": "Please upload a CSV file."
        }), 400

    if not uploaded_file.filename.lower().endswith(".csv"):
        return jsonify({
            "error": "Only CSV files are supported."
        }), 400

    temporary_path = None

    try:

        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=".csv",
            delete=False
        ) as temporary_file:

            uploaded_file.save(temporary_file)
            temporary_path = temporary_file.name

        report = profile_csv(temporary_path)

        return jsonify(report)

    except (OSError, ValueError) as error:

        return jsonify({
            "error": str(error)
        }), 400

    finally:

        if temporary_path and os.path.exists(temporary_path):
            os.remove(temporary_path)


@app.route("/api/clean", methods=["POST"])
def clean_dataset():

    uploaded_file = request.files.get("file")

    if uploaded_file is None or uploaded_file.filename == "":
        return jsonify({
            "error": "Please upload a CSV file."
        }), 400

    if not uploaded_file.filename.lower().endswith(".csv"):
        return jsonify({
            "error": "Only CSV files are supported."
        }), 400

    # Read selected cleaning operations.
    replace_missing = request.form.get("replace_missing") == "true"
    remove_missing = request.form.get("remove_missing") == "true"
    remove_duplicates = request.form.get("remove_duplicates") == "true"
    standardise = request.form.get("standardise") == "true"

    if replace_missing and remove_missing:
        return jsonify({
            "error": "Choose either Replace Missing Values or Remove Missing Rows, not both."
        }), 400

    temporary_paths = []

    try:

        # Save the original uploaded dataset.
        with tempfile.NamedTemporaryFile(
            mode="wb",
            suffix=".csv",
            delete=False
        ) as original_file:

            uploaded_file.save(original_file)
            original_path = original_file.name

        temporary_paths.append(original_path)

        current_path = original_path

        operations_applied = []

        # Helper to create an output file for each operation.
        def create_output_path():

            output = tempfile.NamedTemporaryFile(
                suffix=".csv",
                delete=False
            )

            output_path = output.name
            output.close()

            temporary_paths.append(output_path)

            return output_path

        # 1. Replace missing values.
        if replace_missing:

            output_path = create_output_path()

            replace_missing_values(current_path, output_path)

            current_path = output_path
            operations_applied.append("replace_missing")

        # 2. Remove rows containing missing values.
        if remove_missing:

            output_path = create_output_path()

            remove_missing_rows(current_path, output_path)

            current_path = output_path
            operations_applied.append("remove_missing")

        # 3. Remove duplicate records.
        if remove_duplicates:

            output_path = create_output_path()

            remove_duplicate_rows(current_path, output_path)

            current_path = output_path
            operations_applied.append("remove_duplicates")

        # 4. Standardise dataset values.
        if standardise:

            output_path = create_output_path()

            standardise_data(current_path, output_path)

            current_path = output_path
            operations_applied.append("standardise")

        # Generate a comparison summary.
        summary = generate_cleaning_summary(
            original_path,
            current_path
        )

        # Read the cleaned CSV.
        with open(current_path, "r", encoding="utf-8-sig") as cleaned_file:
            cleaned_csv = cleaned_file.read()

        return jsonify({
            "message": "Dataset cleaned successfully.",
            "operations_applied": operations_applied,
            "cleaning_summary": summary,
            "cleaned_csv": cleaned_csv
        })

    except (OSError, ValueError) as error:

        return jsonify({
            "error": str(error)
        }), 400

    finally:

        # Delete temporary files.
        for path in temporary_paths:

            if os.path.exists(path):
                os.remove(path)

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "error": "File is too large. Maximum allowed size is 16 MB."
    }), 413


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
