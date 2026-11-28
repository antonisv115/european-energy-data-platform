import json
import os
import tempfile

from datetime import datetime, timezone
from pathlib import Path


# project paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def get_raw_path(dataset, area, day):
    # build raw file path
    return RAW_DIR / dataset / f"{area}_{day}.json"


def _write_json_temp(target, content):
    # write complete temporary file
    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=target.parent,
            prefix=f".{target.stem}-",
            suffix=".tmp",
            delete=False,
        ) as temp:
            temp_path = Path(temp.name)

            json.dump(
                content,
                temp,
                ensure_ascii=False,
                indent=2,
            )

            # flush data to disk
            temp.flush()
            os.fsync(temp.fileno())

    except Exception:
        # remove incomplete temporary file
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)
        raise

    return temp_path


def save_raw(dataset, area, day, payload, source_url):
    # prepare file paths
    raw_path = get_raw_path(dataset, area, day)
    metadata_path = raw_path.with_suffix(".metadata.json")

    raw_path.parent.mkdir(parents=True, exist_ok=True)

    # never overwrite existing snapshots
    if raw_path.exists() or metadata_path.exists():
        raise FileExistsError(
            f"Raw snapshot already exists or is incomplete: {raw_path}"
        )

    # prepare metadata
    metadata = {
        "dataset": dataset,
        "area": area,
        "day": day,
        "source_url": source_url,
        "downloaded_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "api_generated_at": payload.get("generated_at"),
        "schema_version": payload.get("schema_version"),
    }

    raw_temp = None
    metadata_temp = None
    metadata_published = False

    try:
        # write both temporary files
        raw_temp = _write_json_temp(raw_path, payload)
        metadata_temp = _write_json_temp(
            metadata_path, metadata
        )

        # publish metadata first
        os.link(metadata_temp, metadata_path)
        metadata_published = True

        # publish raw json last
        os.link(raw_temp, raw_path)

    except Exception:
        # clean metadata if raw was not published
        if metadata_published and not raw_path.exists():
            metadata_path.unlink(missing_ok=True)
        raise

    finally:
        # remove temporary filenames
        if raw_temp is not None:
            raw_temp.unlink(missing_ok=True)

        if metadata_temp is not None:
            metadata_temp.unlink(missing_ok=True)

    return raw_path


def load_raw(dataset, area, day):
    path = get_raw_path(dataset, area, day)
    metadata_path = path.with_suffix(".metadata.json")

    # check metadata file
    if not metadata_path.exists():
        raise FileNotFoundError(f"Missing metadata: {metadata_path}")

    # read saved json
    with path.open("r", encoding="utf-8") as file:
        payload = json.load(file)

    # read metadata
    with metadata_path.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    # check json structure
    if (
        not isinstance(payload, dict)
        or not isinstance(payload.get("data"), list)
        or not isinstance(payload.get("series"), list)
    ):
        raise ValueError(f"Invalid raw data: {path}")

    # check dataset metadata
    if (
        metadata.get("dataset") != dataset
        or metadata.get("area") != area
        or metadata.get("day") != day
    ):
        raise ValueError(f"Metadata mismatch: {metadata_path}")

    # check schema version
    if metadata.get("schema_version") != payload.get("schema_version"):
        raise ValueError(f"Schema mismatch: {path}")

    return payload, metadata
