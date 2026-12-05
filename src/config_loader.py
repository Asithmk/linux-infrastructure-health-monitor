"""Load and validate infrastructure monitoring configuration."""

from pathlib import Path
import math

import yaml


REQUIRED_METRICS = {
    "cpu_percent",
    "memory_percent",
    "disk_percent",
}


def _validate_thresholds(thresholds: dict) -> None:
    """Validate warning and critical thresholds."""

    if set(thresholds) != REQUIRED_METRICS:
        raise ValueError(
            "Thresholds must define cpu_percent, memory_percent, "
            "and disk_percent."
        )

    for metric_name, limits in thresholds.items():
        if not isinstance(limits, dict):
            raise ValueError(
                f"Threshold settings for '{metric_name}' must be a mapping."
            )

        if set(limits) != {"warning", "critical"}:
            raise ValueError(
                f"'{metric_name}' must define warning and critical thresholds."
            )

        warning = limits["warning"]
        critical = limits["critical"]

        for name, value in (
            ("warning", warning),
            ("critical", critical),
        ):
            if (
                not isinstance(value, (int, float))
                or isinstance(value, bool)
                or not 0 <= value <= 100
            ):
                raise ValueError(
                    f"'{metric_name}' {name} threshold must be "
                    "a number between 0 and 100."
                )

        if warning >= critical:
            raise ValueError(
                f"'{metric_name}' warning threshold must be "
                "lower than its critical threshold."
            )


def _validate_network_targets(targets: list) -> None:
    """Validate configured TCP network targets."""

    for index, target in enumerate(targets):
        if not isinstance(target, dict):
            raise ValueError(
                f"Network target at index {index} must be a mapping."
            )

        host = target.get("host")
        port = target.get("port")
        timeout = target.get("timeout", 3.0)

        if not isinstance(host, str) or not host.strip():
            raise ValueError(
                f"Network target at index {index} "
                "must have a non-empty host."
            )

        if (
            not isinstance(port, int)
            or isinstance(port, bool)
            or not 1 <= port <= 65535
        ):
            raise ValueError(
                f"Network target '{host}' must have a port "
                "between 1 and 65535."
            )

        if (
            not isinstance(timeout, (int, float))
            or isinstance(timeout, bool)
            or not math.isfinite(timeout)
            or timeout <= 0
        ):
            raise ValueError(
                f"Network target '{host}' timeout must be greater than zero."
            )


def load_config(config_path: str = "config/config.yaml") -> dict:
    """
    Load and validate infrastructure monitoring configuration.

    Returns the configuration as a dictionary.
    Raises ValueError if the YAML content or structure is invalid.
    """

    path = Path(config_path)

    try:
        with path.open("r", encoding="utf-8") as config_file:
            config = yaml.safe_load(config_file)
    except yaml.YAMLError as error:
        raise ValueError(
            f"Invalid YAML configuration: {error}"
        ) from error

    if not isinstance(config, dict):
        raise ValueError("Configuration must contain a YAML mapping.")

    monitoring = config.get("monitoring")
    thresholds = config.get("thresholds")

    if not isinstance(monitoring, dict):
        raise ValueError("'monitoring' must be a mapping.")

    if not isinstance(thresholds, dict):
        raise ValueError("'thresholds' must be a mapping.")

    required_settings = {
        "disk_path",
        "network_targets",
        "process_names",
    }

    missing_settings = required_settings - monitoring.keys()

    if missing_settings:
        missing = ", ".join(sorted(missing_settings))
        raise ValueError(f"Missing monitoring settings: {missing}")

    disk_path = monitoring["disk_path"]

    if not isinstance(disk_path, str) or not disk_path.strip():
        raise ValueError("'disk_path' must be a non-empty string.")

    network_targets = monitoring["network_targets"]

    if not isinstance(network_targets, list):
        raise ValueError("'network_targets' must be a list.")

    _validate_network_targets(network_targets)

    process_names = monitoring["process_names"]

    if not isinstance(process_names, list):
        raise ValueError("'process_names' must be a list.")

    if not all(
        isinstance(name, str) and name.strip()
        for name in process_names
    ):
        raise ValueError(
            "'process_names' must contain non-empty strings."
        )

    _validate_thresholds(thresholds)

    return config
