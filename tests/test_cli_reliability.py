
import sys

import pytest

from scripts import run_pipeline


@pytest.mark.parametrize(
    "continue_on_error,expected_days",
    [
        (False, ["2026-09-01"]),
        (True, ["2026-09-01", "2026-09-02"]),
    ],
)
def test_cli_failure_modes(
    monkeypatch, continue_on_error, expected_days
):
    # simulate a failed day
    processed = []

    def fake_process_day(day):
        processed.append(day)

        if day == "2026-09-01":
            raise RuntimeError("Simulated pipeline failure")

        return {
            "prices": 96,
            "generation": 1440,
            "price_source": "cache",
            "generation_source": "cache",
        }

    # prevent log file creation
    monkeypatch.setattr(
        run_pipeline, "configure_logging", lambda: None
    )

    monkeypatch.setattr(
        run_pipeline, "process_day", fake_process_day
    )

    arguments = [
        "run_pipeline.py",
        "--start", "2026-09-01",
        "--end", "2026-09-02",
    ]

    if continue_on_error:
        arguments.append("--continue-on-error")

    monkeypatch.setattr(sys, "argv", arguments)

    result = run_pipeline.main()

    assert result == 1
    assert processed == expected_days
