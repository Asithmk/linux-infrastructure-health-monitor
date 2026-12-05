# Linux Infrastructure Health Monitor

A Python-based infrastructure monitoring tool that collects system resource metrics, checks TCP network connectivity, monitors running processes, evaluates configurable health thresholds, and generates structured JSON health reports.

## Project Status

Functional portfolio project. Developed and tested locally on macOS, with automated test and Linux runtime validation through GitHub Actions on Ubuntu.

## Features

- **System Monitoring:** Collects CPU, memory, and disk usage using `psutil`.
- **Network Monitoring:** Checks TCP connectivity to configured hosts and ports and measures connection latency.
- **Process Monitoring:** Checks whether configured processes are running and reports their process IDs.
- **Health Evaluation:** Classifies monitored metrics as `HEALTHY`, `WARNING`, or `CRITICAL` using configurable thresholds.
- **Configuration Management:** Loads and validates monitoring settings from YAML configuration files.
- **JSON Reporting:** Generates timestamped JSON infrastructure health reports.
- **Application Logging:** Records application activity and errors through centralized logging.
- **Command-Line Interface:** Runs monitoring with configurable input and output paths.
- **Recovery Utility:** Provides controlled command execution with argument validation, timeouts, and shell execution disabled.
- **Automated Testing:** Includes unit and integration tests using pytest.
- **Continuous Integration:** GitHub Actions runs automated tests and a Linux application smoke test on Ubuntu.

## Technology Stack

- Python 3.13
- psutil
- PyYAML
- pytest
- pytest-cov
- Git and GitHub Actions
- Linux (Ubuntu CI environment)

## Project Structure

```text
linux-infrastructure-health-monitor/
├── .github/
│   └── workflows/
│       └── ci.yml
├── config/
│   └── config.yaml
├── src/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py
│   ├── config_loader.py
│   ├── health_evaluator.py
│   ├── logger.py
│   ├── monitor.py
│   ├── network_checks.py
│   ├── recovery.py
│   ├── reporting.py
│   ├── service_monitor.py
│   └── system_checks.py
├── tests/
├── .gitignore
├── pytest.ini
├── requirements.txt
└── requirements-dev.txt
```

## Installation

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

Install runtime dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the monitor with the default configuration:

```bash
python -m src
```

Specify a configuration file and report output directory:

```bash
python -m src --config config/config.yaml --output-dir reports
```

The application collects the configured metrics, evaluates their health status, and saves a timestamped JSON report in the selected output directory.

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

Thresholds determine when monitored resource usage is classified as `WARNING` or `CRITICAL`.

## Testing

Install development dependencies:

```bash
python -m pip install -r requirements-dev.txt
```

Run the complete test suite:

```bash
python -m pytest -v
```

Run tests with coverage:

```bash
python -m pytest -v \
  --cov=src \
  --cov-report=term-missing \
  --cov-fail-under=90
```

**Current test results:**
- 109 passing tests
- 100% local statement coverage
- GitHub Actions enforces a minimum coverage threshold of 90%

The test suite includes unit and integration tests covering all Python modules under `src/`.

## Continuous Integration

GitHub Actions runs on an Ubuntu Linux runner using Python 3.13 for pushes and pull requests targeting `main`.

The workflow:

1. Installs project development dependencies.
2. Runs the automated test suite.
3. Enforces the minimum test coverage threshold.
4. Executes the application on Ubuntu.
5. Verifies Linux platform detection, system metrics, monitoring result structures, and JSON report generation.

## Current Limitations

- Process monitoring checks process names; it does not inspect systemd service state.
- Network monitoring measures TCP connection latency, not ICMP ping latency.
- The recovery utility executes explicitly supplied commands but is not integrated into automatic service recovery workflows.
- Local development and execution have been verified on macOS. Linux application runtime has been smoke-tested through GitHub Actions on Ubuntu.

## Author

Information Engineering student at the Technical University of Munich (TUM).

GitHub: https://github.com/Asithmk
