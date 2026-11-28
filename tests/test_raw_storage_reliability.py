
import os

import pytest

from energy_platform import raw_storage


@pytest.fixture
def isolated_raw(monkeypatch, tmp_path):
    # use temporary raw directory
    monkeypatch.setattr(raw_storage, "RAW_DIR", tmp_path)
    return tmp_path


@pytest.fixture
def sample_payload():
    # sample api response
    return {
        "schema_version": "2.0",
        "series": [{"id": "day_ahead_price"}],
        "data": [],
    }


def test_safe_save_and_load(isolated_raw, sample_payload):
    # save and read complete snapshot
    path = raw_storage.save_raw(
        "prices",
        "DE-LU",
        "2026-09-04",
        sample_payload,
        "https://example.test/api",
    )

    loaded, metadata = raw_storage.load_raw(
        "prices", "DE-LU", "2026-09-04"
    )

    assert path.exists()
    assert loaded == sample_payload
    assert metadata["dataset"] == "prices"
    assert metadata["area"] == "DE-LU"


def test_serialization_failure(isolated_raw):
    # reject content that cannot be serialized
    bad_payload = {
        "schema_version": "2.0",
        "series": [],
        "data": [object()],
    }

    with pytest.raises(TypeError):
        raw_storage.save_raw(
            "prices",
            "DE-LU",
            "2026-09-04",
            bad_payload,
            "https://example.test/api",
        )

    path = raw_storage.get_raw_path(
        "prices", "DE-LU", "2026-09-04"
    )

    assert not path.exists()
    assert not path.with_suffix(".metadata.json").exists()
    assert not list(isolated_raw.rglob("*.tmp"))


def test_publication_failure(
    isolated_raw, sample_payload, monkeypatch
):
    # simulate failure when publishing raw json
    original_link = os.link
    calls = 0

    def failing_link(source, destination):
        nonlocal calls
        calls += 1

        if calls == 2:
            raise OSError("Simulated storage failure")

        return original_link(source, destination)

    monkeypatch.setattr(raw_storage.os, "link", failing_link)

    with pytest.raises(OSError, match="Simulated storage failure"):
        raw_storage.save_raw(
            "prices",
            "DE-LU",
            "2026-09-04",
            sample_payload,
            "https://example.test/api",
        )

    path = raw_storage.get_raw_path(
        "prices", "DE-LU", "2026-09-04"
    )

    assert not path.exists()
    assert not path.with_suffix(".metadata.json").exists()
    assert not list(isolated_raw.rglob("*.tmp"))


def test_existing_snapshot_not_overwritten(
    isolated_raw, sample_payload
):
    # protect saved raw data
    path = raw_storage.save_raw(
        "prices",
        "DE-LU",
        "2026-09-04",
        sample_payload,
        "https://example.test/api",
    )

    original_content = path.read_bytes()

    with pytest.raises(FileExistsError):
        raw_storage.save_raw(
            "prices",
            "DE-LU",
            "2026-09-04",
            sample_payload,
            "https://example.test/api",
        )

    assert path.read_bytes() == original_content
