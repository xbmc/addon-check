from unittest.mock import patch

import pytest
import requests

from kodi_addon_checker.addons.Repository import Repository


INDEX_URL = "https://example.org/addons.xml.gz"


def test_index_download_failure_reports_branch_url_and_cause():
    error = requests.exceptions.RetryError("Too many retries")
    with patch.object(requests.Session, "get", side_effect=error):
        with pytest.raises(RuntimeError) as exc:
            Repository("piers", INDEX_URL)

    assert "piers" in str(exc.value)
    assert INDEX_URL in str(exc.value)
    assert str(error) in str(exc.value)
    assert exc.value.__cause__ is error


def test_index_http_error_fails_during_construction():
    response = requests.Response()
    response.status_code = 404
    response.url = INDEX_URL
    with patch.object(requests.Session, "get", return_value=response):
        with pytest.raises(RuntimeError, match="404") as exc:
            Repository("piers", INDEX_URL)

    assert isinstance(exc.value.__cause__, requests.exceptions.HTTPError)
