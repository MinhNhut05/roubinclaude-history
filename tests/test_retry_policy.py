from shared.retry_policy import BACKOFF_SECONDS, MAX_ATTEMPTS, get_backoff_schedule


def test_retry_policy_matches_phase_two_contract() -> None:
    schedule = list(get_backoff_schedule())

    assert schedule == [1, 2, 4, 8, 16, 32]
    assert len(schedule) == MAX_ATTEMPTS == 6
    assert schedule[-1] == BACKOFF_SECONDS[-1] == 32
