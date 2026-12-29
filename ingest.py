import os
from datetime import datetime

import httpx
from dotenv import load_dotenv
from sqlalchemy import select

from database import SessionLocal
from models import Article, Source, Topic

load_dotenv()

API_KEY = os.getenv("GUARDIAN_API_KEY")
GUARDIAN_URL = "https://content.guardianapis.com/search"

# topic name -> search query. Adding a topic later is just a new line here.
TOPICS = {
    "AI": "artificial intelligence",
    "Economics": "economy OR inflation",
    "Europe": "European Union",
}


def fetch_guardian(query: str, page_size: int = 50) -> list[dict]:
    params = {
        "q": query,
        "show-fields": "headline,trailText,thumbnail",
        "order-by": "newest",
        "page-size": page_size,
        "api-key": API_KEY,
    }
    response = httpx.get(GUARDIAN_URL, params=params, timeout=30)
    response.raise_for_status()  # raises an error on 4xx/5xx instead of failing silently
    return response.json()["response"]["results"]


def get_or_create_source(session, name: str, country: str) -> Source:
    source = session.scalar(select(Source).where(Source.name == name))
    if source is None:
        source = Source(name=name, country=country)
        session.add(source)
        session.commit()
    return source


def get_or_create_topic(session, name: str, query: str) -> Topic:
    topic = session.scalar(select(Topic).where(Topic.name == name))
    if topic is None:
        topic = Topic(name=name, search_query=query)
        session.add(topic)
        session.commit()
    return topic


def ingest_topic(session, topic: Topic, source: Source) -> int:
    """Fetch articles for one topic and save new ones. Returns count of new articles."""
    new_count = 0

    for item in fetch_guardian(topic.search_query):
        url = item["webUrl"]
        article = session.scalar(select(Article).where(Article.url == url))

        if article is None:
            fields = item.get("fields", {})
            article = Article(
                source_id=source.id,
                title=fields.get("headline", item["webTitle"]),
                description=fields.get("trailText"),
                url=url,
                image_url=fields.get("thumbnail"),
                published_at=datetime.fromisoformat(
                    item["webPublicationDate"].replace("Z", "+00:00")
                ),
            )
            session.add(article)
            new_count += 1

        # An article we already have may match an additional topic
        if topic not in article.topics:
            article.topics.append(topic)

    session.commit()
    return new_count


def run_ingestion() -> None:
    with SessionLocal() as session:
        source = get_or_create_source(session, "The Guardian", "United Kingdom")

        for name, query in TOPICS.items():
            topic = get_or_create_topic(session, name, query)
            try:
                added = ingest_topic(session, topic, source)
                print(f"{name}: {added} new articles")
            except httpx.HTTPError as error:
                session.rollback()
                print(f"{name}: failed ({error})")


if __name__ == "__main__":
    run_ingestion()