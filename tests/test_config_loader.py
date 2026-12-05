"""Tests for YAML configuration loading."""

import pytest
import yaml

from src.config_loader import load_config


VALID_CONFIG = {
    "monitoring": {
        "disk_path": "/",
        "network_targets": [
            {
                "host": "example.com",
                "port": 443,
                "timeout": 3.0,
            }
        ],
        "process_names": ["python"],
    },
    "thresholds": {
        "cpu_percent": {"warning": 70.0, "critical": 90.0},
        "memory_percent": {"warning": 75.0, "critical": 90.0},
        "disk_percent": {"warning": 80.0, "critical": 95.0},
    },
}


def test_load_valid_config(tmp_path):
    """A valid YAML configuration should load successfully."""

    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        yaml.safe_dump(VALID_CONFIG),
        encoding="utf-8",
    )

    config = load_config(str(config_file))

    assert config == VALID_CONFIG


def test_load_config_with_missing_monitoring_section(tmp_path):
    """A missing monitoring section should raise ValueError."""

    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "thresholds: {}\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="monitoring"):
        load_config(str(config_file))


def test_load_config_with_missing_thresholds(tmp_path):
    """A missing thresholds section should raise ValueError."""

    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        yaml.safe_dump({"monitoring": {
            "disk_path": "/",
            "network_targets": [],
            "process_names": [],
        }}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="thresholds"):
        load_config(str(config_file))


def test_load_config_with_invalid_yaml(tmp_path):
    """Malformed YAML should raise ValueError."""

    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "monitoring:\n  network_targets: [\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid YAML"):
        load_config(str(config_file))


def test_load_config_with_invalid_monitoring_type(tmp_path):
    """The monitoring section must be a mapping."""

    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        "monitoring: invalid\nthresholds: {}\n",
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="monitoring"):
        load_config(str(config_file))


def test_load_config_with_missing_disk_path(tmp_path):
    """Required monitoring settings must be present."""

    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        yaml.safe_dump({
            "monitoring": {
                "network_targets": [],
                "process_names": [],
            },
            "thresholds": {},
        }),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="disk_path"):
        load_config(str(config_file))
