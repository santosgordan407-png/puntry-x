
import csv
import os
import requests
from io import StringIO


def fetch_csv(feed_url):
    """DOWNLOAD A CSV FEED FROM A TRUSTED DATA PROVIDER."""
    if not feed_url:
        raise ValueError("FEED URL IS REQUIRED.")

    response = requests.get(feed_url, timeout=30)
    response.raise_for_status()

    return list(csv.DictReader(StringIO(response.text)))


def import_fixtures(feed_url):
    """IMPORT FIXTURE ROWS FROM A CSV FEED."""
    rows = fetch_csv(feed_url)

    required = {"home_team", "away_team", "date"}

    if not rows:
        return []

    if not required.issubset(rows[0].keys()):
        raise ValueError(
            "FIXTURE CSV MUST CONTAIN: home_team, away_team, date"
        )

    return rows


def import_results(feed_url):
    """IMPORT COMPLETED MATCH RESULTS FROM A CSV FEED."""
    rows = fetch_csv(feed_url)

    required = {"home_team", "away_team", "home_goals", "away_goals"}

    if not rows:
        return []

    if not required.issubset(rows[0].keys()):
        raise ValueError(
            "RESULT CSV MUST CONTAIN: home_team, away_team, home_goals, away_goals"
        )

    return rows


def run_automation():
    fixtures_url = os.getenv("FIXTURES_CSV_URL")
    results_url = os.getenv("RESULTS_CSV_URL")

    output = {
        "fixtures": [],
        "results": [],
        "errors": []
    }

    try:
        if fixtures_url:
            output["fixtures"] = import_fixtures(fixtures_url)
    except Exception as error:
        output["errors"].append(f"FIXTURES: {error}")

    try:
        if results_url:
            output["results"] = import_results(results_url)
    except Exception as error:
        output["errors"].append(f"RESULTS: {error}")

    return output
