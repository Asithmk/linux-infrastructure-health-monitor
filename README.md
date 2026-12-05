# Linux Infrastructure Health Monitor

A Python-based infrastructure monitoring tool that collects system resource metrics, checks TCP network connectivity, monitors running processes, evaluates configurable health thresholds, and generates structured JSON reports.

## Project Status

Currently in development.

## Features

- **System Monitoring:** Collects CPU, memory, and disk usage.
- **Network Monitoring:** Checks TCP connectivity and measures connection latency.
- **Process Monitoring:** Checks whether specified processes are running.
- **Health Evaluation:** Classifies metrics as HEALTHY, WARNING, or CRITICAL using configurable thresholds.
- **Configuration:** Loads monitoring settings and thresholds from YAML.
- **JSON Reporting:** Generates timestamped infrastructure health reports.
- **Command-Line Interface:** Runs monitoring through a Python CLI.
- **Automated Testing:** Includes unit and integration tests using pytest.
- **Continuous Integration:** GitHub Actions workflow for automated testing on Ubuntu Linux.

## Technology Stack

- Python 3.13
- psutil
- PyYAML
- pytest
- Git and GitHub Actions

## Project Structure

```text
linux-infrastructure-health-monitor/
├── .github/
│   └── workflows/
│       └── ci.yml
├── config/
│   └── config.yaml
├── reports/
├── src/
│   ├── cli.py
│   ├── config_loader.py
│   ├── health_evaluator.py
│   ├── monitor.py
│   ├── network_checks.py
│   ├── recovery.py
│   ├── reporting.py
│   ├── service_monitor.py
│   └── system_checks.py
├── tests/
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## Setup

Clone the repository:

```bash
git clone https://github.com/Asithmk/linux-infrastructure-health-monitor.git
cd linux-infrastructure-health-monitor
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the monitor with the default configuration:

```bash
python -m src
```

Specify a custom configuration or report directory:

```bash
python -m src --config config/config.yaml --output-dir reports
```

## Configuration

Monitoring targets, process names, and health thresholds are defined in `config/config.yaml`.

Example:

```yaml
monitoring:
  disk_path: "/"
  network_targets:
    - host: "example.com"
      port: 443
      timeout: 3.0
  process_names:
    - "python"

thresholds:
  cpu_percent:
    warning: 70.0
    critical: 90.0
  memory_percent:
    warning: 75.0
    critical: 90.0
  disk_percent:
    warning: 80.0
    critical: 95.0
```

## Testing

Run the complete test suite:

```bash
python -m pytest -v
```
Current test suite: **109 passing tests with 100% code coverage**.

The test suite includes unit and integration tests covering all Python modules under `src/`.

GitHub Actions enforces a minimum test coverage threshold of 90% using pytest-cov.

## Continuous Integration

GitHub Actions runs the automated test suite on an Ubuntu Linux runner using Python 3.13 for pushes and pull requests targeting `main`.

## Current Limitations

- Process monitoring checks process names; it does not inspect systemd service state.
- Network monitoring measures TCP connection latency, not ICMP ping latency.
- Recovery command execution is implemented as a controlled utility but is not yet integrated into automatic recovery workflows.
- Local development and execution have been verified on macOS. Linux execution is being validated through CI.

## Author

Information Engineering student at the Technical University of Munich (TUM).

GitHub: [@Asithmk](https://github.com/Asithmk)
