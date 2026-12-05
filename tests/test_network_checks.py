"""Tests for network connectivity monitoring."""

from unittest.mock import patch

from src.network_checks import check_tcp_connectivity


@patch("src.network_checks.socket.create_connection")
@patch("src.network_checks.time.perf_counter")
def test_tcp_connectivity_success(mock_timer, mock_connect):
    """A successful TCP connection should return reachable=True."""
    mock_timer.side_effect = [10.0, 10.025]

    result = check_tcp_connectivity("example.com", 443)

    assert result["host"] == "example.com"
    assert result["port"] == 443
    assert result["reachable"] is True
    assert result["latency_ms"] == 25.0
    assert result["error"] is None

    mock_connect.assert_called_once_with(
        ("example.com", 443),
        timeout=3.0,
    )


@patch("src.network_checks.socket.create_connection")
def test_tcp_connectivity_connection_refused(mock_connect):
    """A refused connection should return reachable=False."""
    mock_connect.side_effect = ConnectionRefusedError(
        "Connection refused"
    )

    result = check_tcp_connectivity("127.0.0.1", 8080)

    assert result["host"] == "127.0.0.1"
    assert result["port"] == 8080
    assert result["reachable"] is False
    assert result["latency_ms"] is None
    assert result["error"] == "Connection refused"


@patch("src.network_checks.socket.create_connection")
def test_tcp_connectivity_timeout(mock_connect):
    """A connection timeout should return reachable=False."""
    mock_connect.side_effect = TimeoutError("Connection timed out")

    result = check_tcp_connectivity(
        "example.com",
        443,
        timeout=1.0,
    )

    assert result["reachable"] is False
    assert result["latency_ms"] is None
    assert result["error"] == "Connection timed out"

    mock_connect.assert_called_once_with(
        ("example.com", 443),
        timeout=1.0,
    )
