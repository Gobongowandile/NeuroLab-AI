
import json
import sys

from modules.profiler import profile_csv


def main():

    if len(sys.argv) != 2:
        print("Usage: python main.py <csv_file>")
        return

    file_path = sys.argv[1]

    try:
        report = profile_csv(file_path)

        print("\n===== NeuroLab-AI Data Profiling Report =====\n")

        print(json.dumps(report, indent=4))

        print("\n===== Analysis Completed =====")

    except (OSError, ValueError, csv.Error) as error:
        print(f"Analysis failed: {error}")


if __name__ == "__main__":
    import csv
    main()
