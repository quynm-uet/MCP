"""Filesystem sync logic for delivery_v2."""

from __future__ import annotations

import shutil
from dataclasses import dataclass
from pathlib import Path

from .config import ServerSpec


@dataclass(frozen=True)
class SyncPlan:
    """Computed actions for syncing a single server."""

    server_name: str
    source: Path
    destination: Path
    destination_exists: bool


class SyncError(RuntimeError):
    """Raised when syncing fails."""


def plan_sync(spec: ServerSpec) -> SyncPlan:
    return SyncPlan(
        server_name=spec.name,
        source=spec.source,
        destination=spec.destination,
        destination_exists=spec.destination.exists(),
    )


def execute_sync(plan: SyncPlan, *, dry_run: bool) -> None:
    """Replace destination folder with a fresh copy of source."""
    if not plan.source.exists():
        raise SyncError(f"Source not found for {plan.server_name}: {plan.source}")
    if not plan.source.is_dir():
        raise SyncError(f"Source is not a directory for {plan.server_name}: {plan.source}")

    dest_parent = plan.destination.parent
    if not dest_parent.exists() and not dry_run:
        dest_parent.mkdir(parents=True, exist_ok=True)

    if plan.destination.exists():
        if dry_run:
            return
        shutil.rmtree(plan.destination)

    if dry_run:
        return

    shutil.copytree(plan.source, plan.destination)


