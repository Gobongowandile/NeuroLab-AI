
from flask import Flask, jsonify

from modules.profiler import profile_csv

app = Flask(__name__)


@app.route("/api/health", methods=["GET"])
def health():

    return jsonify({
        "application": "NeuroLab-AI Python Engine",
        "status": "Running",
        "message": "Python API is working successfully"
    })


@app.route("/api/profile", methods=["GET"])
def profile():

    file_path = "sample.csv"

    try:
        report = profile_csv(file_path)

        return jsonify(report)

    except (OSError, ValueError) as error:

        return jsonify({
            "error": str(error)
        }), 400


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
