
import argparse
import logging
import sys
from pathlib import Path

from energy_platform.pipeline import iter_days, process_day


# project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = PROJECT_ROOT / "logs"


def configure_logging():
    # create log directory
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    # configure console and file logging
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(
                LOG_DIR / "pipeline.log",
                encoding="utf-8",
            ),
        ],
        force=True,
    )


def main():
    # configure command line
    parser = argparse.ArgumentParser(
        description="Run the European energy ETL pipeline"
    )

    parser.add_argument(
        "--start",
        required=True,
        help="Start date in YYYY-MM-DD format",
    )

    parser.add_argument(
        "--end",
        required=True,
        help="End date in YYYY-MM-DD format",
    )

    parser.add_argument(
        "--continue-on-error",
        action="store_true",
        help="Continue processing after a failed day",
    )

    args = parser.parse_args()

    # validate date range
    try:
        days = list(iter_days(args.start, args.end))
    except ValueError as exc:
        parser.error(str(exc))

    configure_logging()
    logger = logging.getLogger("energy_pipeline")

    logger.info("Pipeline started: %d day(s)", len(days))

    succeeded = 0
    failed_days = []

    for day in days:
        logger.info("Processing day=%s", day)

        try:
            result = process_day(day)

        except Exception:
            # record failure and traceback
            failed_days.append(day)
            logger.exception("Failed day=%s", day)

            if not args.continue_on_error:
                logger.error("Stopping after first failure")
                break

        else:
            succeeded += 1

            logger.info(
                "Completed day=%s prices=%d generation=%d "
                "price_source=%s generation_source=%s",
                day,
                result["prices"],
                result["generation"],
                result["price_source"],
                result["generation_source"],
            )

    # report final status
    logger.info(
        "Pipeline summary: succeeded=%d failed=%d",
        succeeded,
        len(failed_days),
    )

    if failed_days:
        logger.error(
            "Failed dates: %s",
            ", ".join(failed_days),
        )
        return 1

    logger.info("Pipeline completed successfully")
    return 0


if __name__ == "__main__":
    sys.exit(main())
