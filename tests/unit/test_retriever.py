from __future__ import annotations

import pytest
import responses

from langchain_crawlbase import CrawlbaseRetriever


def _register(url: str, body: str):
    responses.add(
        responses.GET,
        "https://api.crawlbase.com/",
        body=body,
        status=200,
        headers={
            "Content-Type": "text/markdown; charset=utf-8",
            "pc_status": "200",
            "original_status": "200",
            "url": url,
        },
    )


def test_requires_urls():
    with pytest.raises(ValueError):
        CrawlbaseRetriever(token="t", urls=[])


@responses.activate
def test_substring_match_filters_results():
    _register("https://a.com", "Apples are red")
    _register("https://b.com", "Bananas are yellow")
    retriever = CrawlbaseRetriever(
        token="t", urls=["https://a.com", "https://b.com"]
    )
    docs = retriever.invoke("apple")
    assert len(docs) == 1
    assert "Apples" in docs[0].page_content


@responses.activate
def test_empty_query_returns_all():
    _register("https://a.com", "first")
    _register("https://b.com", "second")
    retriever = CrawlbaseRetriever(
        token="t", urls=["https://a.com", "https://b.com"]
    )
    docs = retriever.invoke("")
    assert len(docs) == 2


@responses.activate
def test_top_k_limits_results():
    _register("https://a.com", "match here")
    _register("https://b.com", "match here too")
    retriever = CrawlbaseRetriever(
        token="t",
        urls=["https://a.com", "https://b.com"],
        top_k=1,
    )
    docs = retriever.invoke("match")
    assert len(docs) == 1
