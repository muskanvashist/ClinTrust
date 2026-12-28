"""Website: python run.py    Pipeline only: python run.py --data <folder>"""
import argparse
import sys

from backend import config, pipeline, query


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", help="folder with the four CSV files (optional)")
    parser.add_argument("--serve", action="store_true", help="open the website after --data")
    args = parser.parse_args()

    if args.data:
        try:
            report = pipeline.run(args.data)
            result = query.new_guard().check(query.research_cohort())
        except (FileNotFoundError, ValueError) as error:
            sys.exit(f"Error: {error}")
        for name, counts in report["files"].items():
            print(f"{name}: {counts}")
        print("Research answer:", result.get("count", result.get("reason")))
    else:  # website starts empty; secret.key is kept
        for name in ["clintrust.db", "report.json", "rejected_rows.csv"]:
            (config.OUTPUT / name).unlink(missing_ok=True)

    if args.serve or not args.data:
        import uvicorn

        uvicorn.run("backend.api:app", host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()