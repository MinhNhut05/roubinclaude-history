"""Live proxy timing still requires operator confirmation in 02-HUMAN-UAT.md because this phase does not expose a direct LiteLLM backoff timing hook."""

from pathlib import Path

from shared.retry_policy import BACKOFF_SECONDS, MAX_ATTEMPTS


LITELLM_CONFIG = Path("config/litellm/config.yaml")
ROUTING_CONTRACT = Path("config/routing.yaml")


def load_routing_retry_policy() -> dict[str, str | int]:
    retry_policy: dict[str, str | int] = {}
    in_retry_policy = False

    for raw_line in ROUTING_CONTRACT.read_text(encoding="utf-8").splitlines():
        if not raw_line or raw_line.lstrip().startswith("#"):
            continue
        if raw_line == "retry_policy:":
            in_retry_policy = True
            continue
        if raw_line and not raw_line.startswith(" "):
            in_retry_policy = False
        if in_retry_policy and raw_line.startswith("  "):
            field, value = raw_line.strip().split(": ", 1)
            retry_policy[field] = int(value) if value.isdigit() else value

    return retry_policy


def load_litellm_retry_settings() -> tuple[dict[str, int], dict[str, int], dict[str, int]]:
    litellm_settings: dict[str, int] = {}
    router_settings: dict[str, int] = {}
    retry_policy: dict[str, int] = {}
    current_section: str | None = None
    in_retry_policy = False

    for raw_line in LITELLM_CONFIG.read_text(encoding="utf-8").splitlines():
        if not raw_line or raw_line.lstrip().startswith("#"):
            continue

        stripped = raw_line.strip()
        indent = len(raw_line) - len(raw_line.lstrip(" "))

        if indent == 0:
            current_section = stripped.removesuffix(":")
            in_retry_policy = False
            continue

        if current_section == "litellm_settings" and indent == 2:
            field, value = stripped.split(": ", 1)
            litellm_settings[field] = int(value)
            continue

        if current_section == "router_settings" and indent == 2:
            if stripped == "retry_policy:":
                in_retry_policy = True
                continue

            in_retry_policy = False
            field, value = stripped.split(": ", 1)
            router_settings[field] = int(value)
            continue

        if current_section == "router_settings" and in_retry_policy and indent == 4:
            field, value = stripped.split(": ", 1)
            retry_policy[field] = int(value)

    return litellm_settings, router_settings, retry_policy


def test_proxy_retry_contract_matches_shared_retry_policy() -> None:
    routing_retry_policy = load_routing_retry_policy()
    litellm_settings, router_settings, proxy_retry_policy = load_litellm_retry_settings()

    assert tuple(BACKOFF_SECONDS) == (1, 2, 4, 8, 16, 32)
    assert len(BACKOFF_SECONDS) == MAX_ATTEMPTS == 6

    assert routing_retry_policy["max_attempts"] == MAX_ATTEMPTS == 6
    assert routing_retry_policy["strategy"] == "exponential"
    assert routing_retry_policy["initial_delay_seconds"] == BACKOFF_SECONDS[0] == 1
    assert routing_retry_policy["multiplier"] == 2
    assert routing_retry_policy["max_delay_seconds"] == BACKOFF_SECONDS[-1] == 32

    assert litellm_settings["num_retries"] == MAX_ATTEMPTS == 6
    assert router_settings["num_retries"] == MAX_ATTEMPTS == 6
    assert router_settings["retry_after"] == BACKOFF_SECONDS[0] == 1

    assert proxy_retry_policy["AuthenticationErrorRetries"] == 0
    assert proxy_retry_policy["BadRequestErrorRetries"] == 0
    assert proxy_retry_policy["ContentPolicyViolationErrorRetries"] == 0
    assert proxy_retry_policy["InternalServerErrorRetries"] == MAX_ATTEMPTS == 6
    assert proxy_retry_policy["RateLimitErrorRetries"] == MAX_ATTEMPTS == 6
    assert proxy_retry_policy["TimeoutErrorRetries"] == MAX_ATTEMPTS == 6
