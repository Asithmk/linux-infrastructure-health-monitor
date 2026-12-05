"""Tests for JSON health report generation."""

import json

from src.reporting import save_health_report


SAMPLE_REPORT = {
    "overall_status": "HEALTHY",
    "system": {
        "hostname": "test-host",
        "cpu_percent": 25.0,
    },
    "network": [],
    "processes": [],
}


def test_save_health_report_creates_json_file(tmp_path):
    """A health report should be saved as a JSON file."""

    output_path = save_health_report(
        SAMPLE_REPORT,
        str(tmp_path),
    )

    assert output_path.exists()
    assert output_path.suffix == ".json"


def test_saved_report_contains_original_data(tmp_path):
    """Saved JSON should preserve the original report."""

    output_path = save_health_report(
        SAMPLE_REPORT,
        str(tmp_path),
    )

    with output_path.open(encoding="utf-8") as report_file:
        saved_report = json.load(report_file)

    assert saved_report == SAMPLE_REPORT


def test_save_health_report_creates_missing_directory(tmp_path):
    """The output directory should be created automatically."""

    output_dir = tmp_path / "new_reports"

    output_path = save_health_report(
        SAMPLE_REPORT,
        str(output_dir),
    )

    assert output_dir.exists()
    assert output_path.exists()


def test_multiple_reports_have_unique_filenames(tmp_path):
    """Multiple reports should not overwrite each other."""

    first_path = save_health_report(
        SAMPLE_REPORT,
        str(tmp_path),
    )

    second_path = save_health_report(
        SAMPLE_REPORT,
        str(tmp_path),
    )

    assert first_path != second_path
    assert first_path.exists()
    assert second_path.exists()
