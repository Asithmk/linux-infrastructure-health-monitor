"""Integration tests for YAML-configured monitoring."""

import json
from unittest.mock import patch

from src.monitor import run_monitoring_from_config


@patch("src.monitor.collect_system_metrics")
@patch("src.monitor.check_tcp_connectivity")
@patch("src.monitor.check_process_running")
def test_monitoring_runs_from_yaml_config(
    mock_process,
    mock_network,
    mock_system,
    tmp_path,
):
    """YAML settings should control the monitoring workflow."""

    mock_system.return_value = {
        "hostname": "test-host",
        "cpu_percent": 20.0,
        "memory": {"percent": 30.0},
        "disk": {"percent": 40.0},
    }

    mock_network.return_value = {
        "host": "example.com",
        "port": 443,
        "reachable": True,
        "latency_ms": 10.0,
        "error": None,
    }

    mock_process.return_value = {
        "process_name": "python",
        "running": True,
        "process_ids": [1234],
    }

    config_path = "config/config.yaml"

    result = run_monitoring_from_config(
        config_path=config_path,
        output_dir=str(tmp_path),
    )

    assert result["report"]["overall_status"] == "HEALTHY"
    assert result["report"]["network"][0]["reachable"] is True
    assert result["report"]["processes"][0]["running"] is True

    mock_system.assert_called_once_with(disk_path="/")
    mock_network.assert_called_once_with(
        "example.com",
        443,
        3.0,
    )
    mock_process.assert_called_once_with("python")

    with open(result["report_path"], encoding="utf-8") as report_file:
        saved_report = json.load(report_file)

    assert saved_report == result["report"]
