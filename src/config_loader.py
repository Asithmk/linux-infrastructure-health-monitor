"""Load and validate infrastructure monitoring configuration."""

from pathlib import Path

import yaml


def load_config(config_path: str = "config/config.yaml") -> dict:
    """
    Load monitoring configuration from a YAML file.

    Returns the configuration as a dictionary.
    Raises ValueError if the YAML content or structure is invalid.
    """
    path = Path(config_path)

    try:
        with path.open("r", encoding="utf-8") as config_file:
            config = yaml.safe_load(config_file)
    except yaml.YAMLError as error:
        raise ValueError(f"Invalid YAML configuration: {error}") from error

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

    if not isinstance(monitoring["disk_path"], str) or not monitoring["disk_path"]:
        raise ValueError("'disk_path' must be a non-empty string.")

    if not isinstance(monitoring["network_targets"], list):
        raise ValueError("'network_targets' must be a list.")

    if not isinstance(monitoring["process_names"], list):
        raise ValueError("'process_names' must be a list.")

    if not all(
        isinstance(name, str) and name
        for name in monitoring["process_names"]
    ):
        raise ValueError("'process_names' must contain non-empty strings.")

    return config
