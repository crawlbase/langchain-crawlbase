from __future__ import annotations

import pytest
import responses

from langchain_crawlbase import CrawlbaseLoader


def _register(url_match: str, body: str = "# md", status: int = 200, pc: str = "200"):
    responses.add(
        responses.GET,
        "https://api.crawlbase.com/",
        body=body,
        status=status,
        headers={
            "Content-Type": "text/markdown; charset=utf-8",
            "pc_status": pc,
            "original_status": pc,
            "url": url_match,
        },
    )


def test_requires_urls():
    with pytest.raises(ValueError):
        CrawlbaseLoader(token="t", urls=[])


@responses.activate
def test_load_returns_documents():
    _register("https://a.com", body="# A")
    _register("https://b.com", body="# B")
    loader = CrawlbaseLoader(token="t", urls=["https://a.com", "https://b.com"])
    docs = loader.load()
    assert [d.page_content for d in docs] == ["# A", "# B"]
    assert docs[0].metadata["source"] == "https://a.com"
    assert docs[1].metadata["source"] == "https://b.com"


@responses.activate
def test_continues_on_failure_by_default():
    _register("https://a.com", status=429)
    _register("https://b.com", body="# B")
    loader = CrawlbaseLoader(token="t", urls=["https://a.com", "https://b.com"])
    docs = loader.load()
    assert len(docs) == 1
    assert docs[0].page_content == "# B"
