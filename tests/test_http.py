import pytest
import requests

from scraper import http, tudum


def test_session_retries_transient_failures_on_every_method():
    retry = http.session.get_adapter("https://example.com").max_retries
    assert retry.total == http.RETRIES
    assert retry.allowed_methods is None
    assert {429, 500, 502, 503, 504} <= set(retry.status_forcelist)
    assert retry.raise_on_status is False


def test_top10_download_is_repeated_after_a_dropped_connection(monkeypatch):
    calls = []

    def flaky(country):
        calls.append(country)
        if len(calls) == 1:
            raise requests.exceptions.ChunkedEncodingError("connection dropped")
        return "2026-12-13", {"movie": [{"rank": 1}]}

    monkeypatch.setattr(tudum, "_download", flaky)
    monkeypatch.setattr(tudum.time, "sleep", lambda seconds: None)

    assert tudum.fetch_top10("MY") == ("2026-12-13", {"movie": [{"rank": 1}]})
    assert len(calls) == 2


def test_top10_download_gives_up_after_the_last_attempt(monkeypatch):
    def down(country):
        raise requests.ConnectionError("down")

    monkeypatch.setattr(tudum, "_download", down)
    monkeypatch.setattr(tudum.time, "sleep", lambda seconds: None)

    with pytest.raises(requests.ConnectionError):
        tudum.fetch_top10("MY")
