"""Evaluate infrastructure metrics against health thresholds."""

DEFAULT_THRESHOLDS = {
    "cpu_percent": {
        "warning": 70.0,
        "critical": 90.0,
    },
    "memory_percent": {
        "warning": 75.0,
        "critical": 90.0,
    },
    "disk_percent": {
        "warning": 80.0,
        "critical": 95.0,
    },
}


def evaluate_metric(
    metric_name: str,
    value: float,
    thresholds: dict,
) -> dict:
    """Evaluate one metric against warning and critical limits."""

    if metric_name not in thresholds:
        raise ValueError(f"Unknown metric: {metric_name}")

    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError("Metric value must be numeric.")

    if not 0 <= value <= 100:
        raise ValueError("Metric value must be between 0 and 100.")

    limits = thresholds[metric_name]
    warning = limits["warning"]
    critical = limits["critical"]

    if not 0 <= warning < critical <= 100:
        raise ValueError("Thresholds must satisfy 0 <= warning < critical <= 100.")

    if value >= critical:
        status = "CRITICAL"
    elif value >= warning:
        status = "WARNING"
    else:
        status = "HEALTHY"

    return {
        "metric": metric_name,
        "value": value,
        "status": status,
        "warning_threshold": warning,
        "critical_threshold": critical,
    }
