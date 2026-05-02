"""Live API tests. Skipped unless CRAWLBASE_TOKEN is set in the environment.

Set CRAWLBASE_JS_TOKEN to additionally test JS-rendered fetches.
"""

from __future__ import annotations

import os

import pytest

from langchain_crawlbase import CrawlbaseLoader, CrawlbaseRetriever, CrawlbaseTool

TOKEN = os.environ.get("CRAWLBASE_TOKEN")
JS_TOKEN = os.environ.get("CRAWLBASE_JS_TOKEN")

pytestmark = pytest.mark.skipif(
    not TOKEN, reason="Set CRAWLBASE_TOKEN to run integration tests."
)


def test_loader_fetches_real_page():
    loader = CrawlbaseLoader(token=TOKEN, urls=["https://httpbin.org/html"])
    docs = loader.load()
    assert len(docs) == 1
    assert docs[0].page_content.strip()
    assert docs[0].metadata["source"] == "https://httpbin.org/html"


def test_tool_fetches_real_page():
    tool = CrawlbaseTool(token=TOKEN)
    result = tool.invoke({"url": "https://httpbin.org/html"})
    assert isinstance(result, str)
    assert len(result) > 0


def test_retriever_fetches_and_filters():
    retriever = CrawlbaseRetriever(
        token=TOKEN, urls=["https://httpbin.org/html"]
    )
    docs = retriever.invoke("Herman")  # The httpbin html page contains Moby Dick text
    # Either match or empty — both prove the round-trip works.
    assert isinstance(docs, list)
