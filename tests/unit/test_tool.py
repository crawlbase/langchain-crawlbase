from __future__ import annotations

import responses

from langchain_crawlbase import CrawlbaseTool


def _register(body: str = "# md", status: int = 200, pc: str = "200"):
    responses.add(
        responses.GET,
        "https://api.crawlbase.com/",
        body=body,
        status=status,
        headers={
            "Content-Type": "text/markdown; charset=utf-8",
            "pc_status": pc,
            "original_status": pc,
            "url": "https://example.com",
        },
    )


@responses.activate
def test_tool_returns_markdown():
    _register(body="# Hello")
    tool = CrawlbaseTool(token="t")
    result = tool.invoke({"url": "https://example.com"})
    assert result == "# Hello"


@responses.activate
def test_tool_returns_error_string_on_failure():
    _register(status=429)
    tool = CrawlbaseTool(token="t")
    result = tool.invoke({"url": "https://example.com"})
    assert "Error fetching" in result
    assert "429" in result


def test_tool_metadata():
    tool = CrawlbaseTool(token="t")
    assert tool.name == "crawlbase_fetch"
    assert "Markdown" in tool.description
