"""Config loading for delivery_v2."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class ServerSpec:
    """A single server/toolset sync entry."""

    name: str
    source: Path
    destination: Path
    target_repo_root: Path | None = None


@dataclass(frozen=True)
class DeliveryConfig:
    """Top-level delivery config."""

    servers: tuple[ServerSpec, ...]
    target_repo_root: Path | None = None


class ConfigError(ValueError):
    """Raised when the config file is invalid."""


def _expect_mapping(value: object, *, ctx: str) -> dict[str, object]:
    if not isinstance(value, dict):
        raise ConfigError(f"Expected a mapping at {ctx}, got {type(value).__name__}")
    return value


def _expect_list(value: object, *, ctx: str) -> list[object]:
    if not isinstance(value, list):
        raise ConfigError(f"Expected a list at {ctx}, got {type(value).__name__}")
    return value


def _expect_str(value: object, *, ctx: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ConfigError(f"Expected a non-empty string at {ctx}")
    return value


def load_config(config_path: Path, *, repo_root: Path) -> DeliveryConfig:
    """Load `delivery_v2_servers.yaml`."""
    if not config_path.exists():
        raise ConfigError(f"Config file not found: {config_path}")
    if not config_path.is_file():
        raise ConfigError(f"Config path is not a file: {config_path}")

    raw_obj: object = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    raw = _expect_mapping(raw_obj, ctx="root")

    default_target_repo_root_raw = raw.get("target_repo_root")
    default_target_repo_root: Path | None = None
    if default_target_repo_root_raw is not None:
        default_target_repo_root = Path(
            _expect_str(default_target_repo_root_raw, ctx="root.target_repo_root")
        )

    servers_raw = _expect_list(raw.get("servers"), ctx="root.servers")
    servers: list[ServerSpec] = []
    for idx, item in enumerate(servers_raw):
        item_map = _expect_mapping(item, ctx=f"root.servers[{idx}]")

        name = _expect_str(item_map.get("name"), ctx=f"root.servers[{idx}].name")
        source = Path(_expect_str(item_map.get("source"), ctx=f"root.servers[{idx}].source"))
        destination = Path(
            _expect_str(item_map.get("destination"), ctx=f"root.servers[{idx}].destination")
        )
        server_target_repo_root_raw = item_map.get("target_repo_root")
        server_target_repo_root: Path | None = None
        if server_target_repo_root_raw is not None:
            server_target_repo_root = Path(
                _expect_str(
                    server_target_repo_root_raw, ctx=f"root.servers[{idx}].target_repo_root"
                )
            )

        servers.append(
            ServerSpec(
                name=name,
                source=(repo_root / source).resolve(),
                destination=(repo_root / destination).resolve(),
                target_repo_root=(repo_root / server_target_repo_root).resolve()
                if server_target_repo_root is not None
                else None,
            )
        )

    return DeliveryConfig(
        servers=tuple(servers),
        target_repo_root=(repo_root / default_target_repo_root).resolve()
        if default_target_repo_root is not None
        else None,
    )


