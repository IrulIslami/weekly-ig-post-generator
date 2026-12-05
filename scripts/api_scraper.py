from fastapi import FastAPI
from pydantic import BaseModel, Field

from scripts.scrape_articles import process_item

app = FastAPI(title="News Scraper API")


class ArticleInput(BaseModel):
    title: str = ""
    link: str = ""
    original_link: str = ""
    contentSnippet: str = ""
    snippet: str = ""


class ScrapeRequest(BaseModel):
    articles: list[ArticleInput] = Field(default_factory=list)
    max_chars: int = Field(default=4000, ge=0, le=20000)
    timeout: int = Field(default=20, ge=1, le=60)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/scrape")
def scrape_endpoint(payload: ScrapeRequest) -> list[dict]:
    results = []
    for art in payload.articles:
        raw_item = {
            "title": art.title,
            "link": art.link or art.original_link,
            "contentSnippet": art.contentSnippet or art.snippet,
        }
        results.append(
            process_item(
                raw_item,
                timeout=payload.timeout,
                max_chars=payload.max_chars,
            )
        )
    return results