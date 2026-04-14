from pathlib import Path


ROUTING_CONTRACT = Path("config/routing.yaml")


def load_default_routes() -> dict[str, dict[str, str]]:
    routes: dict[str, dict[str, str]] = {}
    in_default_routes = False
    current_route: str | None = None

    for raw_line in ROUTING_CONTRACT.read_text(encoding="utf-8").splitlines():
        if not raw_line or raw_line.lstrip().startswith("#"):
            continue
        if raw_line == "default_routes:":
            in_default_routes = True
            continue
        if raw_line and not raw_line.startswith(" "):
            in_default_routes = False
            current_route = None
        if not in_default_routes:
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
    routes = load_default_routes()

    assert set(routes) == {"opus", "sonnet", "haiku"}
    assert routes["opus"]["public_model"] == "claude-opus-4-6"
    assert routes["opus"]["upstream"] == "ram"
    assert routes["opus"]["upstream_model"] == "claude-opus-4.6"
    assert routes["opus"]["notes"] == "Opus -> claude-opus-4-6 -> RAM -> claude-opus-4.6"

    assert routes["sonnet"]["public_model"] == "claude-sonnet-4-6"
    assert routes["sonnet"]["upstream"] == "mgr"
    assert routes["sonnet"]["upstream_model"] == "cx/gpt-5.4"
    assert routes["sonnet"]["notes"] == "Sonnet -> claude-sonnet-4-6 -> MGR -> cx/gpt-5.4"

    assert routes["haiku"]["public_model"] == "claude-haiku-4-5"
    assert routes["haiku"]["upstream"] == "mgr"
    assert routes["haiku"]["upstream_model"] == "cx/gpt-5.1-codex-mini-high"
    assert routes["haiku"]["notes"] == "Haiku -> claude-haiku-4-5 -> MGR -> cx/gpt-5.1-codex-mini-high"
