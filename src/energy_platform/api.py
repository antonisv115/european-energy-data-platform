
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# energy charts api
BASE_URL = "https://api.energy-charts.info"


def create_session():
    # configure retries
    retry_policy = Retry(
        total=3,
        connect=3,
        read=3,
        status=3,
        backoff_factor=1,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET"}),
        respect_retry_after_header=True,
        raise_on_status=False,
    )

    # create http session
    session = requests.Session()

    session.mount(
        "https://",
        HTTPAdapter(max_retries=retry_policy),
    )

    return session


def fetch_dataset(endpoint, params):
    # request api data
    with create_session() as session:
        response = session.get(
            f"{BASE_URL}{endpoint}",
            params=params,
            timeout=(5, 30),
        )

        response.raise_for_status()
        payload = response.json()
        source_url = response.url

    # validate response structure
    if not isinstance(payload, dict):
        raise ValueError("Invalid API response")

    if not isinstance(payload.get("data"), list):
        raise ValueError("Missing or invalid data")

    if not isinstance(payload.get("series"), list):
        raise ValueError("Missing or invalid series")

    return payload, source_url
