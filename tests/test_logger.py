"""Tests for centralized application logging."""

import logging

import pytest

from src.logger import configure_logger


def test_configure_logger_creates_log_file(tmp_path):
    """Logger should create a file and write log messages."""
    log_file = tmp_path / "monitor.log"

    logger = configure_logger(
        name="test_file_logger",
        log_file=str(log_file),
    )

    logger.info("Monitoring started")

    for handler in logger.handlers:
        handler.flush()

    assert log_file.exists()
    assert "Monitoring started" in log_file.read_text(encoding="utf-8")


def test_logger_writes_timestamp_and_level(tmp_path):
    """Log records should contain timestamps and severity levels."""
    log_file = tmp_path / "monitor.log"

    logger = configure_logger(
        name="test_format_logger",
        log_file=str(log_file),
    )

    logger.warning("High CPU usage detected")

    for handler in logger.handlers:
        handler.flush()

    content = log_file.read_text(encoding="utf-8")

    assert "WARNING" in content
    assert "High CPU usage detected" in content
    assert "|" in content


def test_logger_respects_log_level(tmp_path):
    """Messages below the configured level should be ignored."""
    log_file = tmp_path / "monitor.log"

    logger = configure_logger(
        name="test_level_logger",
        log_level="ERROR",
        log_file=str(log_file),
    )

    logger.warning("This should not appear")
    logger.error("This should appear")

    for handler in logger.handlers:
        handler.flush()

    content = log_file.read_text(encoding="utf-8")

    assert "This should appear" in content
    assert "This should not appear" not in content


def test_logger_rejects_invalid_log_level(tmp_path):
    """Invalid logging levels should raise ValueError."""
    with pytest.raises(ValueError, match="Invalid log level"):
        configure_logger(
            name="test_invalid_logger",
            log_level="INVALID",
            log_file=str(tmp_path / "monitor.log"),
        )


def test_logger_does_not_duplicate_handlers(tmp_path):
    """Repeated initialization should not add duplicate handlers."""
    log_file = tmp_path / "monitor.log"

    logger = configure_logger(
        name="test_duplicate_logger",
        log_file=str(log_file),
    )

    initial_handler_count = len(logger.handlers)

    configure_logger(
        name="test_duplicate_logger",
        log_file=str(log_file),
    )

    assert len(logger.handlers) == initial_handler_count == 2
