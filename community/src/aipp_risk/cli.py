"""Command-line interface for the Community SDK."""
import argparse
import csv
import json
from dataclasses import asdict

from . import __version__, historical_risk


def main():
    parser = argparse.ArgumentParser(description="Historical VaR and expected shortfall")
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument("csv", help="CSV with a return column in decimal units")
    parser.add_argument("--confidence", type=float, default=.95)
    args = parser.parse_args()
    try:
        with open(args.csv, newline="", encoding="utf-8-sig") as source:
            observations = [float(row["return"]) for row in csv.DictReader(source)]
        risk = historical_risk(observations, args.confidence)
    except (OSError, ValueError, KeyError, TypeError, csv.Error) as error:
        parser.error(f"Check the numeric return column and confidence level ({error})")
    print(json.dumps(dict(samples=len(observations), confidence=args.confidence,
                          **asdict(risk)), allow_nan=False))
