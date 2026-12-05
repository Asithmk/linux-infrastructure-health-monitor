"""Tests for the central monitoring engine."""

from unittest.mock import patch

from src.monitor import collect_health_report


HEALTHY_SYSTEM = {
    "hostname": "test-host",
    "cpu_percent": 30.0,
    "memory": {"percent": 40.0},
    "disk": {"percent": 50.0},
}


@patch("src.monitor.collect_system_metrics")
@patch("src.monitor.check_tcp_connectivity")
@patch("src.monitor.check_process_running")
def test_collect_health_report(
    mock_process,
    mock_network,
    mock_system,
):
    """The report should combine all monitoring results."""

    mock_system.return_value = HEALTHY_SYSTEM

    mock_network.return_value = {
        "host": "example.com",
        "port": 443,
        "reachable": True,
        "latency_ms": 12.5,
        "error": None,
    }

    mock_process.return_value = {
        "process_name": "nginx",
        "running": True,
        "process_ids": [1234],
    }

    report = collect_health_report(
        network_targets=[
            {"host": "example.com", "port": 443}
        ],
        process_names=["nginx"],
    )

    assert "timestamp" in report
    assert report["overall_status"] == "HEALTHY"
    assert report["system"]["hostname"] == "test-host"
    assert len(report["metrics"]) == 3
    assert report["network"][0]["reachable"] is True
    assert report["processes"][0]["running"] is True


@patch("src.monitor.collect_system_metrics")
def test_collect_health_report_without_targets(mock_system):
    """The engine should support empty network and process lists."""

    mock_system.return_value = HEALTHY_SYSTEM

    report = collect_health_report()

    assert report["overall_status"] == "HEALTHY"
    assert report["network"] == []
    assert report["processes"] == []


@patch("src.monitor.collect_system_metrics")
@patch("src.monitor.check_tcp_connectivity")
def test_collect_health_report_uses_custom_timeout(
    mock_network,
    mock_system,
):
    """Custom network timeouts should be passed to the checker."""

    mock_system.return_value = HEALTHY_SYSTEM
    mock_network.return_value = {"reachable": True}

    collect_health_report(
        network_targets=[
            {
                "host": "localhost",
                "port": 8080,
                "timeout": 1.5,
            }
        ]
    )

    mock_network.assert_called_once_with(
        "localhost",
        8080,
        1.5,
    )


@patch("src.monitor.collect_system_metrics")
def test_critical_metric_produces_critical_status(mock_system):
    """A critical resource metric should make the report critical."""

    system = {
        **HEALTHY_SYSTEM,
        "cpu_percent": 95.0,
    }
    mock_system.return_value = system

    report = collect_health_report()

    assert report["overall_status"] == "CRITICAL"


@patch("src.monitor.collect_system_metrics")
@patch("src.monitor.check_process_running")
def test_missing_process_produces_warning(
    mock_process,
    mock_system,
):
    """A missing monitored process should produce a warning."""

    mock_system.return_value = HEALTHY_SYSTEM
    mock_process.return_value = {
        "process_name": "nginx",
        "running": False,
        "process_ids": [],
    }

    report = collect_health_report(process_names=["nginx"])

    assert report["overall_status"] == "WARNING"


@patch("src.monitor.collect_system_metrics")
@patch("src.monitor.check_tcp_connectivity")
def test_unreachable_network_produces_warning(
    mock_network,
    mock_system,
):
    """An unreachable network target should produce a warning."""

    mock_system.return_value = HEALTHY_SYSTEM
    mock_network.return_value = {
        "host": "example.com",
        "port": 443,
        "reachable": False,
        "latency_ms": None,
        "error": "Connection refused",
    }

    report = collect_health_report(
        network_targets=[
            {"host": "example.com", "port": 443}
        ]
    )

    assert report["overall_status"] == "WARNING"


@patch("src.monitor.collect_system_metrics")
def test_custom_thresholds_are_used(mock_system):
    """The monitoring engine should accept custom thresholds."""

    mock_system.return_value = {
        **HEALTHY_SYSTEM,
        "cpu_percent": 65.0,
    }

    thresholds = {
        "cpu_percent": {"warning": 60.0, "critical": 85.0},
        "memory_percent": {"warning": 75.0, "critical": 90.0},
        "disk_percent": {"warning": 80.0, "critical": 95.0},
    }

    report = collect_health_report(thresholds=thresholds)

    assert report["overall_status"] == "WARNING"
    assert report["metrics"][0]["status"] == "WARNING"


@patch("src.monitor.collect_system_metrics")
def test_high_cpu_usage_produces_warning(mock_system):
    """CPU usage at the warning threshold should produce a warning."""
    mock_system.return_value = {
        **HEALTHY_SYSTEM,
        "cpu_percent": 70.0,
    }

    report = collect_health_report()

    assert report["overall_status"] == "WARNING"
    assert report["metrics"][0]["status"] == "WARNING"


@patch("src.monitor.collect_system_metrics")
def test_cpu_usage_at_critical_threshold_produces_critical(mock_system):
    """CPU usage at the critical threshold should produce a critical status."""
    mock_system.return_value = {
        **HEALTHY_SYSTEM,
        "cpu_percent": 90.0,
    }

    report = collect_health_report()

    assert report["overall_status"] == "CRITICAL"
    assert report["metrics"][0]["status"] == "CRITICAL"


@patch("src.monitor.collect_system_metrics")
def test_critical_memory_usage_produces_critical(mock_system):
    """Memory usage at 90% should produce a critical status."""
    mock_system.return_value = {
        **HEALTHY_SYSTEM,
        "memory": {"percent": 90.0},
    }

    report = collect_health_report()

    assert report["overall_status"] == "CRITICAL"
    assert report["metrics"][1]["status"] == "CRITICAL"


@patch("src.monitor.collect_system_metrics")
def test_critical_disk_usage_produces_critical(mock_system):
    """Disk usage at 95% should produce a critical status."""
    mock_system.return_value = {
        **HEALTHY_SYSTEM,
        "disk": {"percent": 95.0},
    }

    report = collect_health_report()

    assert report["overall_status"] == "CRITICAL"
    assert report["metrics"][2]["status"] == "CRITICAL"


@patch("src.monitor.logger.exception")
@patch("src.monitor.configure_logger")
@patch("src.config_loader.load_config")
def test_config_loading_failure_is_logged_and_propagated(
    mock_load_config,
    mock_configure_logger,
    mock_log_exception,
):
    """Configuration failures should be logged and re-raised."""
    import pytest

    mock_load_config.side_effect = ValueError("Invalid configuration")

    with pytest.raises(ValueError, match="Invalid configuration"):
        from src.monitor import run_monitoring_from_config
        run_monitoring_from_config()

    mock_configure_logger.assert_called_once_with()
    mock_log_exception.assert_called_once_with(
        "Failed to load monitoring configuration."
    )
