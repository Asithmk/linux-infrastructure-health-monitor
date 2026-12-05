"""JSON reporting utilities for infrastructure monitoring."""

import json
from datetime import datetime, timezone
from pathlib import Path


def save_health_report(
    report: dict,
    output_dir: str = "reports",
) -> Path:
    """
    Save a health report as a timestamped JSON file.

    Creates the output directory if it does not exist.
    Returns the path to the saved report.
    """
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%dT%H%M%S_%fZ"
    )

    output_path = directory / f"health_report_{timestamp}.json"

    with output_path.open("w", encoding="utf-8") as report_file:
        json.dump(
            report,
            report_file,
            indent=4,
            ensure_ascii=False,
        )
        report_file.write("\n")

    return output_path
