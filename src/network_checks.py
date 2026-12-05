"""Network connectivity monitoring utilities."""

import socket
import time


def check_tcp_connectivity(
    host: str,
    port: int,
    timeout: float = 3.0,
) -> dict:
    """
    Check TCP connectivity to a host and port.

    Returns connection status and response time.
    """
    start_time = time.perf_counter()

    try:
        with socket.create_connection(
            (host, port),
            timeout=timeout,
        ):
            latency_ms = (
                time.perf_counter() - start_time
            ) * 1000

            return {
                "host": host,
                "port": port,
                "reachable": True,
                "latency_ms": round(latency_ms, 2),
                "error": None,
            }

    except (OSError, TimeoutError) as error:
        return {
            "host": host,
            "port": port,
            "reachable": False,
            "latency_ms": None,
            "error": str(error),
        }
