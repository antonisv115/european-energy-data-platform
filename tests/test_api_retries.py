
from energy_platform.api import create_session


def test_retry_configuration():
    # check http retry policy
    with create_session() as session:
        adapter = session.get_adapter(
            "https://api.energy-charts.info"
        )

        retry = adapter.max_retries

        assert retry.total == 3
        assert retry.backoff_factor == 1
        assert retry.allowed_methods == frozenset({"GET"})
        assert set(retry.status_forcelist) == {
            429, 500, 502, 503, 504
        }
        assert retry.respect_retry_after_header is True
