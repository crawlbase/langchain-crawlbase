# Changelog

All notable changes to `langchain-crawlbase` are documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0] — 2026-05-02

### Added
- `CrawlbaseClient` — synchronous HTTP wrapper around the Crawlbase Crawling API.
- `CrawlbaseLoader` — LangChain `BaseLoader` returning Markdown `Document`s.
- `CrawlbaseTool` — LangChain `BaseTool` for agent function-calling.
- `CrawlbaseRetriever` — LangChain `BaseRetriever` with substring matching over fetched seed URLs.
- Unit tests with mocked HTTP via `responses`.
- Integration tests gated on `CRAWLBASE_TOKEN`.
