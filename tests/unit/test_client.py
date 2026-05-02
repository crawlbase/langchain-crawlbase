from __future__ import annotations

import pytest
import responses

from langchain_crawlbase._client import CrawlbaseClient, CrawlbaseError


def _register(body: str = "# Hello", status: int = 200, headers: dict | None = None):
    default_headers = {
        "Content-Type": "text/markdown; charset=utf-8",
        "pc_status": "200",
        "original_status": "200",
        "url": "https://example.com",
    }
    if headers:
        default_headers.update(headers)
    responses.add(
        responses.GET,
        "https://api.crawlbase.com/",
        body=body,
        status=status,
        headers=default_headers,
    )


def test_requires_token():
    with pytest.raises(ValueError):
        CrawlbaseClient(token="")


@responses.activate
def test_fetch_returns_markdown_body():
    _register(body="# Page")
    client = CrawlbaseClient(token="tok")
    resp = client.fetch("https://example.com")
    assert resp.body == "# Page"
    assert resp.pc_status == 200
    assert resp.original_status == 200
    assert resp.metadata()["source"] == "https://example.com"


@responses.activate
def test_fetch_passes_token_and_format():
    _register()
    client = CrawlbaseClient(token="my-tok")
    client.fetch("https://example.com/foo bar")
    sent = responses.calls[0].request.url
    assert "token=my-tok" in sent
    assert "format=md" in sent
    # URL should be percent-encoded
    assert "https%3A%2F%2Fexample.com%2Ffoo%20bar" in sent


@responses.activate
def test_unauthorized_raises():
    _register(status=401, body="bad token")
    client = CrawlbaseClient(token="t")
    with pytest.raises(CrawlbaseError, match="401"):
        client.fetch("https://example.com")


@responses.activate
def test_rate_limit_raises():
    _register(status=429, body="slow down")
    client = CrawlbaseClient(token="t")
    with pytest.raises(CrawlbaseError, match="429"):
        client.fetch("https://example.com")


@responses.activate
def test_pc_status_error_raises():
    _register(headers={"pc_status": "503"})
    client = CrawlbaseClient(token="t")
    with pytest.raises(CrawlbaseError, match="pc_status=503"):
        client.fetch("https://example.com")
