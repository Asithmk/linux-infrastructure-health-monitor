"""Process and service monitoring utilities."""

import psutil


def check_process_running(process_name: str) -> dict:
    """
    Check whether a process with the given name is running.

    Returns the process name, running status and matching PIDs.
    """
    matching_pids = []

    for process in psutil.process_iter(["pid", "name"]):
        try:
            name = process.info["name"]

            if name and name.lower() == process_name.lower():
                matching_pids.append(process.info["pid"])

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return {
        "process_name": process_name,
        "running": len(matching_pids) > 0,
        "process_ids": matching_pids,
    }
