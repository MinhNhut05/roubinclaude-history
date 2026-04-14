from pathlib import Path


ROUTING_CONTRACT = Path("config/routing.yaml")


def load_default_routes() -> dict[str, dict[str, str]]:
    routes: dict[str, dict[str, str]] = {}
    current_route: str | None = None

    for raw_line in ROUTING_CONTRACT.read_text(encoding="utf-8").splitlines():
        if not raw_line or raw_line.lstrip().startswith("#"):
            continue
        if raw_line == "default_routes:":
            continue
        if raw_line.startswith("  ") and not raw_line.startswith("    "):
            current_route = raw_line.strip().removesuffix(":")
            routes[current_route] = {}
            continue
        if raw_line.startswith("    ") and current_route:
            field, value = raw_line.strip().split(": ", 1)
            routes[current_route][field] = value.strip('"')

    return routes


def test_default_route_mapping_matches_phase_two_contract() -> None:
    assert load_default_routes() == {
        "opus": {
            "public_model": "claude-opus-4-6",
            "upstream": "ram",
            "upstream_model": "claude-opus-4.6",
        },
        "sonnet": {
            "public_model": "claude-sonnet-4-6",
            "upstream": "mgr",
            "upstream_model": "cx/gpt-5.4",
        },
        "haiku": {
            "public_model": "claude-haiku-4-5",
            "upstream": "mgr",
            "upstream_model": "cx/gpt-5.1-codex-mini-high",
        },
    }
