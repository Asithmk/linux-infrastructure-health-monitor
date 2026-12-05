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


def write_config(tmp_path, config):
    """Write a configuration dictionary to a temporary YAML file."""
    config_file = tmp_path / "config.yaml"
    config_file.write_text(
        yaml.safe_dump(config),
        encoding="utf-8",
    )
    return config_file


@pytest.mark.parametrize("port", [0, 65536, -1, True])
def test_load_config_with_invalid_network_port(tmp_path, port):
    """Invalid TCP ports should be rejected."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["network_targets"][0]["port"] = port

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="port"):
        load_config(str(config_file))


@pytest.mark.parametrize("host", ["", "   ", None, 123])
def test_load_config_with_invalid_network_host(tmp_path, host):
    """Network targets must have a valid non-empty host string."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["network_targets"][0]["host"] = host

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="host"):
        load_config(str(config_file))


@pytest.mark.parametrize("timeout", [0, -1, True, "3"])
def test_load_config_with_invalid_network_timeout(tmp_path, timeout):
    """Network timeouts must be positive numeric values."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["network_targets"][0]["timeout"] = timeout

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="timeout"):
        load_config(str(config_file))


@pytest.mark.parametrize("value", [-1, 101, True])
def test_load_config_with_invalid_threshold_value(tmp_path, value):
    """Threshold values must be numeric percentages from 0 to 100."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["thresholds"]["cpu_percent"]["warning"] = value

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="threshold"):
        load_config(str(config_file))


def test_load_config_with_warning_above_critical(tmp_path):
    """Warning thresholds must be lower than critical thresholds."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["thresholds"]["cpu_percent"] = {
        "warning": 95,
        "critical": 90,
    }

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="lower than"):
        load_config(str(config_file))


def test_load_config_with_missing_metric_threshold(tmp_path):
    """All required infrastructure metrics must have thresholds."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    del config["thresholds"]["disk_percent"]

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="Thresholds must define"):
        load_config(str(config_file))


def test_load_config_with_missing_warning_threshold(tmp_path):
    """Each metric must define both warning and critical thresholds."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    del config["thresholds"]["cpu_percent"]["warning"]

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="warning and critical"):
        load_config(str(config_file))


def test_load_config_with_invalid_network_target_type(tmp_path):
    """Each network target must be a mapping."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["network_targets"] = ["example.com"]

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="must be a mapping"):
        load_config(str(config_file))


@pytest.mark.parametrize("timeout", [float("nan"), float("inf"), float("-inf")])
def test_load_config_with_non_finite_timeout(tmp_path, timeout):
    """Network timeouts must be finite numbers."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["network_targets"][0]["timeout"] = timeout

    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="timeout"):
        load_config(str(config_file))


def test_load_config_with_non_mapping_threshold_settings(tmp_path):
    """Each metric's threshold settings must be a mapping."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["thresholds"]["cpu_percent"] = "invalid"
    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="must be a mapping"):
        load_config(str(config_file))


def test_load_config_with_non_mapping_root(tmp_path):
    """The YAML root must be a mapping."""
    config_file = tmp_path / "config.yaml"
    config_file.write_text("- item\n", encoding="utf-8")

    with pytest.raises(ValueError, match="YAML mapping"):
        load_config(str(config_file))


@pytest.mark.parametrize("disk_path", ["", "   ", None, 123])
def test_load_config_with_invalid_disk_path(tmp_path, disk_path):
    """The disk path must be a non-empty string."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["disk_path"] = disk_path
    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="disk_path"):
        load_config(str(config_file))


def test_load_config_with_non_list_network_targets(tmp_path):
    """Network targets must be provided as a list."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["network_targets"] = "example.com"
    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="network_targets.*must be a list"):
        load_config(str(config_file))


def test_load_config_with_non_list_process_names(tmp_path):
    """Process names must be provided as a list."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["process_names"] = "python"
    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="process_names.*must be a list"):
        load_config(str(config_file))


@pytest.mark.parametrize("process_name", ["", "   ", None, 123])
def test_load_config_with_invalid_process_names(tmp_path, process_name):
    """Process names must contain non-empty strings."""
    config = yaml.safe_load(yaml.safe_dump(VALID_CONFIG))
    config["monitoring"]["process_names"] = [process_name]
    config_file = write_config(tmp_path, config)

    with pytest.raises(ValueError, match="non-empty strings"):
        load_config(str(config_file))
