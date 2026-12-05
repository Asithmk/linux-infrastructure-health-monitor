"""Tests for infrastructure health evaluation."""

import pytest

from src.health_evaluator import (
    DEFAULT_THRESHOLDS,
    evaluate_metric,
)


@pytest.mark.parametrize(
    ("metric", "value", "expected"),
    [
        ("cpu_percent", 50.0, "HEALTHY"),
        ("cpu_percent", 70.0, "WARNING"),
        ("cpu_percent", 89.9, "WARNING"),
        ("cpu_percent", 90.0, "CRITICAL"),
        ("memory_percent", 74.9, "HEALTHY"),
        ("memory_percent", 75.0, "WARNING"),
        ("memory_percent", 90.0, "CRITICAL"),
        ("disk_percent", 79.9, "HEALTHY"),
        ("disk_percent", 80.0, "WARNING"),
        ("disk_percent", 95.0, "CRITICAL"),
    ],
)
def test_metric_status(metric, value, expected):
    """Metrics should receive the correct threshold status."""
    result = evaluate_metric(metric, value, DEFAULT_THRESHOLDS)

    assert result["status"] == expected
    assert result["metric"] == metric
    assert result["value"] == value


def test_custom_thresholds():
    """Custom thresholds should override the defaults."""
    thresholds = {
        "cpu_percent": {
            "warning": 60.0,
            "critical": 85.0,
        }
    }

    result = evaluate_metric("cpu_percent", 70.0, thresholds)

    assert result["status"] == "WARNING"
    assert result["warning_threshold"] == 60.0
    assert result["critical_threshold"] == 85.0


def test_unknown_metric_is_rejected():
    """Unknown metric names should raise ValueError."""
    with pytest.raises(ValueError):
        evaluate_metric("temperature", 50.0, DEFAULT_THRESHOLDS)


@pytest.mark.parametrize("value", [-1, 101, float("nan"), float("inf"), True])
def test_invalid_metric_values_are_rejected(value):
    """Invalid or out-of-range values should be rejected."""
    with pytest.raises(ValueError):
        evaluate_metric("cpu_percent", value, DEFAULT_THRESHOLDS)


@pytest.mark.parametrize(
    ("warning", "critical"),
    [
        (90.0, 70.0),
        (70.0, 70.0),
        (-1.0, 90.0),
        (70.0, 101.0),
    ],
)
def test_invalid_thresholds_are_rejected(warning, critical):
    """Warning and critical thresholds must be valid and ordered."""
    thresholds = {
        "cpu_percent": {
            "warning": warning,
            "critical": critical,
        }
    }

    with pytest.raises(ValueError):
        evaluate_metric("cpu_percent", 50.0, thresholds)
