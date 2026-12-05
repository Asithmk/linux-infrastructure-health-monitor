"""Central infrastructure health-monitoring engine."""

import logging
from datetime import datetime, timezone

from src.health_evaluator import (
    DEFAULT_THRESHOLDS,
    evaluate_metric,
)
from src.logger import configure_logger
from src.network_checks import check_tcp_connectivity
from src.service_monitor import check_process_running
from src.system_checks import collect_system_metrics


logger = logging.getLogger("infrastructure_monitor")


def collect_health_report(
    disk_path: str = "/",
    network_targets: list[dict] | None = None,
    process_names: list[str] | None = None,
    thresholds: dict | None = None,
) -> dict:
    """Collect infrastructure metrics and evaluate overall health."""

    network_targets = network_targets or []
    process_names = process_names or []

    if thresholds is None:
        thresholds = DEFAULT_THRESHOLDS

    system_metrics = collect_system_metrics(disk_path=disk_path)

    metric_values = {
        "cpu_percent": system_metrics["cpu_percent"],
        "memory_percent": system_metrics["memory"]["percent"],
        "disk_percent": system_metrics["disk"]["percent"],
    }

    metric_results = [
        evaluate_metric(name, value, thresholds)
        for name, value in metric_values.items()
    ]

    network_results = [
        check_tcp_connectivity(
            target["host"],
            target["port"],
            target.get("timeout", 3.0),
        )
        for target in network_targets
    ]

    process_results = [
        check_process_running(process_name)
        for process_name in process_names
    ]

    statuses = [result["status"] for result in metric_results]

    statuses.extend(
        "HEALTHY" if result["reachable"] else "WARNING"
        for result in network_results
    )

    statuses.extend(
        "HEALTHY" if result["running"] else "WARNING"
        for result in process_results
    )

    if "CRITICAL" in statuses:
        overall_status = "CRITICAL"
    elif "WARNING" in statuses:
        overall_status = "WARNING"
    else:
        overall_status = "HEALTHY"

    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "overall_status": overall_status,
        "system": system_metrics,
        "metrics": metric_results,
        "network": network_results,
        "processes": process_results,
    }


def run_monitoring(
    disk_path: str = "/",
    network_targets: list[dict] | None = None,
    process_names: list[str] | None = None,
    thresholds: dict | None = None,
    output_dir: str = "reports",
) -> dict:
    """
    Collect a health report and save it as a JSON file.

    Returns the report together with the saved report path.
    """
    configure_logger()

    from src.reporting import save_health_report

    logger.info("Infrastructure monitoring started.")

    try:
        report = collect_health_report(
            disk_path=disk_path,
            network_targets=network_targets,
            process_names=process_names,
            thresholds=thresholds,
        )

        report_path = save_health_report(
            report,
            output_dir=output_dir,
        )

        logger.info(
            "Monitoring completed. Overall status: %s",
            report["overall_status"],
        )
        logger.info("Health report saved to: %s", report_path)

        return {
            "report": report,
            "report_path": str(report_path),
        }

    except Exception:
        logger.exception("Infrastructure monitoring failed.")
        raise


def run_monitoring_from_config(
    config_path: str = "config/config.yaml",
    output_dir: str = "reports",
) -> dict:
    """Run infrastructure monitoring using a YAML configuration file."""

    from src.config_loader import load_config

    configure_logger()

    try:
        config = load_config(config_path)
    except Exception:
        logger.exception("Failed to load monitoring configuration.")
        raise

    monitoring = config["monitoring"]

    return run_monitoring(
        disk_path=monitoring["disk_path"],
        network_targets=monitoring["network_targets"],
        process_names=monitoring["process_names"],
        thresholds=config["thresholds"],
        output_dir=output_dir,
    )
