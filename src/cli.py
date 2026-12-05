"""Command-line interface for infrastructure health monitoring."""

import argparse

from src.logger import configure_logger
from src.monitor import run_monitoring_from_config


def main() -> int:
    """Parse arguments and execute infrastructure monitoring."""

    parser = argparse.ArgumentParser(
        description="Linux Infrastructure Health Monitor"
    )

    parser.add_argument(
        "--config",
        default="config/config.yaml",
        help="Path to the YAML configuration file.",
    )

    parser.add_argument(
        "--output-dir",
        default="reports",
        help="Directory where JSON reports will be saved.",
    )

    args = parser.parse_args()

    logger = configure_logger()

    try:
        result = run_monitoring_from_config(
            config_path=args.config,
            output_dir=args.output_dir,
        )
    except (OSError, ValueError) as error:
        logger.exception("Monitoring command failed.")
        print(f"Monitoring failed: {error}")
        return 1

    report = result["report"]

    print("\nInfrastructure Health Monitor")
    print("-----------------------------")
    print(f"Overall status: {report['overall_status']}")
    print(f"Hostname: {report['system']['hostname']}")
    print(f"Report saved: {result['report_path']}")

    return 0
