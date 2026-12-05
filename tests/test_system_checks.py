"""Tests for system resource monitoring."""

from unittest.mock import patch, Mock

from src.system_checks import (
    get_cpu_usage,
    get_memory_usage,
    get_disk_usage,
    collect_system_metrics,
)


def test_get_cpu_usage():
    with patch(
        "src.system_checks.psutil.cpu_percent",
        return_value=45.5,
    ):
        result = get_cpu_usage()

    assert result == 45.5


def test_get_memory_usage():
    mock_memory = Mock()
    mock_memory.percent = 62.0
    mock_memory.total = 16_000_000_000
    mock_memory.available = 6_080_000_000

    with patch(
        "src.system_checks.psutil.virtual_memory",
        return_value=mock_memory,
    ):
        result = get_memory_usage()

    assert result["percent"] == 62.0
    assert result["total_bytes"] == 16_000_000_000
    assert result["available_bytes"] == 6_080_000_000


def test_get_disk_usage():
    mock_disk = Mock()
    mock_disk.percent = 70.0
    mock_disk.total = 500_000_000_000
    mock_disk.free = 150_000_000_000

    with patch(
        "src.system_checks.psutil.disk_usage",
        return_value=mock_disk,
    ):
        result = get_disk_usage("/")

    assert result["percent"] == 70.0
    assert result["total_bytes"] == 500_000_000_000
    assert result["free_bytes"] == 150_000_000_000


def test_collect_system_metrics():
    with (
        patch("src.system_checks.get_cpu_usage", return_value=25.0),
        patch(
            "src.system_checks.get_memory_usage",
            return_value={
                "percent": 50.0,
                "total_bytes": 1000,
                "available_bytes": 500,
            },
        ),
        patch(
            "src.system_checks.get_disk_usage",
            return_value={
                "percent": 60.0,
                "total_bytes": 2000,
                "free_bytes": 800,
            },
        ),
    ):
        result = collect_system_metrics()

    assert result["cpu_percent"] == 25.0
    assert result["memory"]["percent"] == 50.0
    assert result["disk"]["percent"] == 60.0
    assert "hostname" in result
    assert "platform" in result
