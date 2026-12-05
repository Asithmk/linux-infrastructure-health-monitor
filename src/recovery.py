"""Controlled command execution for service recovery."""

import subprocess


def run_recovery_command(
    command: list[str],
    timeout: float = 10.0,
) -> dict:
    """
    Execute an explicitly configured recovery command.

    Returns the command, execution status, output and error details.
    Shell execution is disabled.
    """
    if not command or not all(
        isinstance(argument, str) and argument
        for argument in command
    ):
        raise ValueError("Command must be a non-empty list of strings.")

    if timeout <= 0:
        raise ValueError("Timeout must be greater than zero.")

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            shell=False,
        )

        return {
            "command": command,
            "success": result.returncode == 0,
            "return_code": result.returncode,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
            "error": None,
        }

    except subprocess.TimeoutExpired:
        return {
            "command": command,
            "success": False,
            "return_code": None,
            "stdout": "",
            "stderr": "",
            "error": f"Command timed out after {timeout} seconds.",
        }

    except OSError as error:
        return {
            "command": command,
            "success": False,
            "return_code": None,
            "stdout": "",
            "stderr": "",
            "error": str(error),
        }
