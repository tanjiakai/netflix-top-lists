"""One shared HTTP session that retries transient failures.

Every source here is a free public endpoint, and any one of them answering a
single request with a 5xx, a 429 or a dropped connection used to fail the whole
daily run. Retrying with backoff rides those out; a source that stays down still
fails, as before.
"""

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

RETRIES = 4
# Waits of roughly 2s, 4s, 8s and 16s between attempts.
BACKOFF = 2
RETRY_STATUSES = (429, 500, 502, 503, 504)


def make_session() -> requests.Session:
    retry = Retry(
        total=RETRIES,
        backoff_factor=BACKOFF,
        status_forcelist=RETRY_STATUSES,
        # The POSTs are read-only GraphQL queries, so they are safe to repeat.
        allowed_methods=None,
        # Hand back the last response instead of raising, so callers'
        # raise_for_status() reports the real status.
        raise_on_status=False,
    )
    adapter = HTTPAdapter(max_retries=retry)
    session = requests.Session()
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session


session = make_session()
