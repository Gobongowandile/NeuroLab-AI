
import os
import tempfile

from flask import Flask, jsonify, request

from modules.profiler import profile_csv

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
