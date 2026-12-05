"""System resource monitoring utilities."""

import platform
import socket

import psutil


def get_cpu_usage(interval: float = 0.1) -> float:
    """Return CPU utilisation as a percentage."""
    return psutil.cpu_percent(interval=interval)


def get_memory_usage() -> dict:
    """Return memory utilisation and capacity information."""
    memory = psutil.virtual_memory()

    return {
        "percent": memory.percent,
        "total_bytes": memory.total,
        "available_bytes": memory.available,
    }


def get_disk_usage(path: str = "/") -> dict:
    """Return disk utilisation and capacity information."""
    disk = psutil.disk_usage(path)

    return {
        "percent": disk.percent,
        "total_bytes": disk.total,
        "free_bytes": disk.free,
    }


def collect_system_metrics(
    disk_path: str = "/",
    cpu_interval: float = 0.1,
) -> dict:
    """Collect a snapshot of system resource metrics."""
    return {
        "hostname": socket.gethostname(),
        "platform": platform.system(),
        "cpu_percent": get_cpu_usage(cpu_interval),
        "memory": get_memory_usage(),
        "disk": get_disk_usage(disk_path),
    }
