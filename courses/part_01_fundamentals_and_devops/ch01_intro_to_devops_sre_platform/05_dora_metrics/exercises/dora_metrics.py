#!/usr/bin/env python3
"""Calcul des 4 métriques DORA à partir d'un journal d'événements de déploiement.

Usage:
    python3 dora_metrics.py

Prérequis:
    Python 3.9+ (bibliothèque standard uniquement, aucune dépendance externe).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import statistics
from typing import Optional


@dataclass(frozen=True)
class DeploymentEvent:
    """Représente un déploiement en production et son impact éventuel."""

    deploy_id: str
    service: str
    commit_at: datetime
    deployed_at: datetime
    caused_incident: bool = False
    incident_resolved_at: Optional[datetime] = None

    def validate(self) -> None:
        if self.deployed_at < self.commit_at:
            raise ValueError(f"{self.deploy_id}: deployed_at précède commit_at")
        if self.caused_incident:
            if self.incident_resolved_at is None:
                raise ValueError(
                    f"{self.deploy_id}: incident signalé sans horodatage de résolution"
                )
            if self.incident_resolved_at < self.deployed_at:
                raise ValueError(
                    f"{self.deploy_id}: incident_resolved_at précède deployed_at"
                )

    @property
    def lead_time_hours(self) -> float:
        delta = self.deployed_at - self.commit_at
        return delta.total_seconds() / 3600.0

    @property
    def recovery_time_minutes(self) -> Optional[float]:
        if not self.caused_incident or self.incident_resolved_at is None:
            return None
        delta = self.incident_resolved_at - self.deployed_at
        return delta.total_seconds() / 60.0


def parse_utc(iso_timestamp: str) -> datetime:
    """Convertit un horodatage ISO 8601 UTC (suffixe 'Z') en objet datetime."""
    return datetime.fromisoformat(iso_timestamp.replace("Z", "+00:00")).astimezone(
        timezone.utc
    )


def build_sample_dataset() -> tuple[datetime, datetime, list[DeploymentEvent]]:
    """Jeu de données simulé sur une fenêtre de 14 jours pour le service orders-api."""
    window_start = parse_utc("2025-03-03T00:00:00Z")
    window_end = parse_utc("2025-03-17T00:00:00Z")

    events = [
        DeploymentEvent(
            deploy_id="DEP-001",
            service="orders-api",
            commit_at=parse_utc("2025-03-03T09:00:00Z"),
            deployed_at=parse_utc("2025-03-03T11:30:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-002",
            service="orders-api",
            commit_at=parse_utc("2025-03-04T10:15:00Z"),
            deployed_at=parse_utc("2025-03-04T14:45:00Z"),
            caused_incident=True,
            incident_resolved_at=parse_utc("2025-03-04T15:30:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-003",
            service="orders-api",
            commit_at=parse_utc("2025-03-05T08:30:00Z"),
            deployed_at=parse_utc("2025-03-05T10:00:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-004",
            service="orders-api",
            commit_at=parse_utc("2025-03-06T13:00:00Z"),
            deployed_at=parse_utc("2025-03-06T16:00:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-005",
            service="orders-api",
            commit_at=parse_utc("2025-03-07T09:00:00Z"),
            deployed_at=parse_utc("2025-03-07T15:00:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-006",
            service="orders-api",
            commit_at=parse_utc("2025-03-10T08:00:00Z"),
            deployed_at=parse_utc("2025-03-10T10:30:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-007",
            service="orders-api",
            commit_at=parse_utc("2025-03-11T11:00:00Z"),
            deployed_at=parse_utc("2025-03-11T13:00:00Z"),
            caused_incident=True,
            incident_resolved_at=parse_utc("2025-03-11T13:25:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-008",
            service="orders-api",
            commit_at=parse_utc("2025-03-12T09:30:00Z"),
            deployed_at=parse_utc("2025-03-12T11:30:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-009",
            service="orders-api",
            commit_at=parse_utc("2025-03-13T14:00:00Z"),
            deployed_at=parse_utc("2025-03-13T17:30:00Z"),
        ),
        DeploymentEvent(
            deploy_id="DEP-010",
            service="orders-api",
            commit_at=parse_utc("2025-03-14T08:45:00Z"),
            deployed_at=parse_utc("2025-03-14T10:15:00Z"),
        ),
    ]
    return window_start, window_end, events


def compute_dora_metrics(
    window_start: datetime,
    window_end: datetime,
    events: list[DeploymentEvent],
) -> dict[str, float | int | None]:
    """Calcule les 4 métriques DORA principales sur une fenêtre donnée."""
    if window_end <= window_start:
        raise ValueError("window_end doit être strictement postérieur à window_start")

    for event in events:
        event.validate()

    in_window = [
        e for e in events if window_start <= e.deployed_at < window_end
    ]
    total_deployments = len(in_window)
    window_days = (window_end - window_start).total_seconds() / 86400.0
    window_weeks = window_days / 7.0

    if total_deployments == 0:
        return {
            "window_days": window_days,
            "total_deployments": 0,
            "deploy_freq_per_day": 0.0,
            "deploy_freq_per_week": 0.0,
            "lead_time_median_hours": None,
            "lead_time_mean_hours": None,
            "failed_deployments": 0,
            "change_failure_rate_pct": 0.0,
            "recovery_median_minutes": None,
            "recovery_mean_minutes": None,
        }

    lead_times = [e.lead_time_hours for e in in_window]
    failed_events = [e for e in in_window if e.caused_incident]
    recovery_times = [
        e.recovery_time_minutes
        for e in failed_events
        if e.recovery_time_minutes is not None
    ]

    return {
        "window_days": window_days,
        "total_deployments": total_deployments,
        "deploy_freq_per_day": total_deployments / window_days,
        "deploy_freq_per_week": total_deployments / window_weeks,
        "lead_time_median_hours": statistics.median(lead_times),
        "lead_time_mean_hours": statistics.mean(lead_times),
        "failed_deployments": len(failed_events),
        "change_failure_rate_pct": (len(failed_events) / total_deployments) * 100.0,
        "recovery_median_minutes": (
            statistics.median(recovery_times) if recovery_times else None
        ),
        "recovery_mean_minutes": (
            statistics.mean(recovery_times) if recovery_times else None
        ),
    }


def print_report(
    window_start: datetime,
    window_end: datetime,
    events: list[DeploymentEvent],
    metrics: dict[str, float | int | None],
) -> None:
    """Affiche le détail des événements et le résumé des métriques DORA."""
    print("=== Journal des déploiements (service: orders-api) ===")
    print(f"Fenêtre d'observation : {window_start.date()} -> {window_end.date()} ({metrics['window_days']:.0f} jours)")
    print()
    print(f"{'ID':<9} {'Déployé (UTC)':<21} {'Lead Time (h)':>13} {'Incident':>10} {'Reprise (min)':>14}")
    print("-" * 71)
    for e in events:
        incident_str = "OUI" if e.caused_incident else "non"
        recovery_str = (
            f"{e.recovery_time_minutes:.1f}"
            if e.recovery_time_minutes is not None
            else "-"
        )
        print(
            f"{e.deploy_id:<9} "
            f"{e.deployed_at.strftime('%Y-%m-%d %H:%M UTC'):<21} "
            f"{e.lead_time_hours:>13.2f} "
            f"{incident_str:>10} "
            f"{recovery_str:>14}"
        )

    print()
    print("=== Synthèse des 4 métriques DORA ===")
    print(
        f"1. Deployment Frequency            : "
        f"{metrics['total_deployments']} déploiements "
        f"({metrics['deploy_freq_per_week']:.2f}/semaine, {metrics['deploy_freq_per_day']:.2f}/jour)"
    )
    print(
        f"2. Lead Time for Changes           : "
        f"médiane = {metrics['lead_time_median_hours']:.2f} h | "
        f"moyenne = {metrics['lead_time_mean_hours']:.2f} h"
    )
    print(
        f"3. Change Failure Rate (CFR)       : "
        f"{metrics['change_failure_rate_pct']:.1f}% "
        f"({metrics['failed_deployments']}/{metrics['total_deployments']} déploiements)"
    )
    if metrics["recovery_median_minutes"] is not None:
        print(
            f"4. Failed Deployment Recovery Time : "
            f"médiane = {metrics['recovery_median_minutes']:.1f} min | "
            f"moyenne = {metrics['recovery_mean_minutes']:.1f} min"
        )
    else:
        print("4. Failed Deployment Recovery Time : aucun incident sur la période")


def main() -> None:
    window_start, window_end, events = build_sample_dataset()
    metrics = compute_dora_metrics(window_start, window_end, events)
    print_report(window_start, window_end, events, metrics)


if __name__ == "__main__":
    main()
