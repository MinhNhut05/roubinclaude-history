"""Configuration loading for the rclaude wrapper."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Mapping
import os


DEFAULT_LITELLM_PORT = "4000"
ROUTE_NAMES = ("opus", "sonnet", "haiku")
REPO_ROOT = Path(__file__).resolve().parents[2]


class ConfigError(RuntimeError):
    """Raised when the wrapper configuration is incomplete or invalid."""


@dataclass(frozen=True)
class LaunchConfig:
    """Resolved launch settings for one wrapper session."""

    repo_root: Path
    env_file: Path
    litellm_port: str
    litellm_master_key: str | None
    default_opus_model: str
    default_sonnet_model: str
    default_haiku_model: str

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.litellm_port}"

    def build_launch_env(
        self,
        base_env: Mapping[str, str] | None = None,
    ) -> dict[str, str]:
        """Return the exact env block the wrapper will pass into claude."""
        if not self.litellm_master_key:
            raise ConfigError(
                f"LITELLM_MASTER_KEY must be set in {self.env_file} or the shell environment."
            )

        launch_env = dict(base_env or os.environ)
        launch_env.update(
            {
                "ANTHROPIC_BASE_URL": self.base_url,
                "ANTHROPIC_API_KEY": self.litellm_master_key,
                "ANTHROPIC_DEFAULT_OPUS_MODEL": self.default_opus_model,
                "ANTHROPIC_DEFAULT_SONNET_MODEL": self.default_sonnet_model,
                "ANTHROPIC_DEFAULT_HAIKU_MODEL": self.default_haiku_model,
            }
        )
        return launch_env

    def redacted_api_key(self) -> str:
        return "REDACTED" if self.litellm_master_key else "MISSING"


def load_launch_config(
    repo_root: Path | None = None,
    *,
    require_api_key: bool = True,
) -> LaunchConfig:
    """Load the wrapper config from the repo-local contract files."""
    resolved_repo_root = repo_root or REPO_ROOT
    env_file = resolved_repo_root / ".env"
    routing_contract = resolved_repo_root / "config" / "routing.yaml"
    env_values = load_env_file(env_file)

    litellm_port = resolve_env_value(
        "LITELLM_PORT",
        env_values,
        default=DEFAULT_LITELLM_PORT,
    )
    litellm_master_key = resolve_env_value("LITELLM_MASTER_KEY", env_values)
    default_routes = load_default_routes(routing_contract)

    if require_api_key and not litellm_master_key:
        raise ConfigError(
            f"LITELLM_MASTER_KEY must be set in {env_file} or the shell environment."
        )

    return LaunchConfig(
        repo_root=resolved_repo_root,
        env_file=env_file,
        litellm_port=litellm_port,
        litellm_master_key=litellm_master_key,
        default_opus_model=default_routes["opus"]["public_model"],
        default_sonnet_model=default_routes["sonnet"]["public_model"],
        default_haiku_model=default_routes["haiku"]["public_model"],
    )


def load_env_file(env_file: Path) -> dict[str, str]:
    """Parse a simple dotenv file without introducing a new dependency."""
    if not env_file.exists():
        return {}

    values: dict[str, str] = {}
    for raw_line in env_file.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, raw_value = line.split("=", 1)
        name = name.removeprefix("export ").strip()
        values[name] = raw_value.strip().strip("'").strip('"')
    return values


def resolve_env_value(
    name: str,
    file_values: Mapping[str, str],
    *,
    default: str | None = None,
) -> str | None:
    """Resolve from .env first, then shell, then a provided default."""
    file_value = file_values.get(name)
    if file_value:
        return file_value

    shell_value = os.environ.get(name)
    if shell_value:
        return shell_value

    return default


def load_default_routes(routing_contract: Path) -> dict[str, dict[str, str]]:
    """Load the public route aliases from config/routing.yaml."""
    if not routing_contract.exists():
        raise ConfigError(f"Missing routing contract: {routing_contract}")

    routes: dict[str, dict[str, str]] = {}
    in_default_routes = False
    current_route: str | None = None

    for raw_line in routing_contract.read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped == "default_routes:":
            in_default_routes = True
            current_route = None
            continue
        if not raw_line.startswith(" "):
            if in_default_routes:
                break
            continue
        if not in_default_routes:
            continue
        if raw_line.startswith("  ") and not raw_line.startswith("    "):
            current_route = stripped.removesuffix(":")
            routes[current_route] = {}
            continue
        if raw_line.startswith("    ") and current_route and ":" in stripped:
            field, value = stripped.split(":", 1)
            routes[current_route][field] = value.strip().strip('"')

    missing_routes = [name for name in ROUTE_NAMES if name not in routes]
    if missing_routes:
        missing = ", ".join(missing_routes)
        raise ConfigError(
            f"Missing default_routes entries in {routing_contract}: {missing}"
        )

    for route_name in ROUTE_NAMES:
        if "public_model" not in routes[route_name]:
            raise ConfigError(
                f"Missing public_model for route {route_name} in {routing_contract}"
            )

    return routes
