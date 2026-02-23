"""
signals/news_fetcher.py
========================
Fetch financial news from RSS feeds for a given ticker/company.
"""

import time
from typing import List
from datetime import datetime
from signals.models import NewsItem


# RSS feeds for financial news
NEWS_FEEDS = {
    "general": [
        "https://feeds.finance.yahoo.com/rss/2.0/headline",
        "https://www.reuters.com/business/finance/rss",
    ],
    "yahoo": "https://feeds.finance.yahoo.com/rss/2.0/headline?s={ticker}&region=US&lang=en-US",
    "seeking_alpha": "https://seekingalpha.com/api/sa/combined/{ticker}.xml",
}


def fetch_yahoo_news(ticker: str, max_items: int = 10) -> List[NewsItem]:
    """Fetch news for a ticker from Yahoo Finance RSS."""
    try:
        import feedparser
        url = NEWS_FEEDS["yahoo"].format(ticker=ticker.upper())
        feed = feedparser.parse(url)
        news_items = []
        for entry in feed.entries[:max_items]:
            news_items.append(NewsItem(
                title=entry.get("title", ""),
                summary=entry.get("summary", entry.get("description", ""))[:500],
                url=entry.get("link", ""),
                published_at=entry.get("published", ""),
                source="Yahoo Finance",
                ticker=ticker.upper(),
            ))
        print(f"[News] Fetched {len(news_items)} articles for {ticker} from Yahoo Finance")
        return news_items
    except ImportError:
        print("feedparser not installed. Run: pip install feedparser")
        return _mock_news(ticker)
    except Exception as e:
        print(f"[News] Error fetching {ticker}: {e}. Using mock data.")
        return _mock_news(ticker)


def _mock_news(ticker: str) -> List[NewsItem]:
    """Return mock news items for demo purposes."""
    return [
        NewsItem(
            title=f"{ticker} Reports Strong Q4 Earnings, Beats Estimates by 12%",
            summary=f"{ticker} reported fourth-quarter earnings that exceeded analyst estimates. Revenue grew 18% YoY driven by strong product demand. Management raised guidance for next year.",
            url=f"https://example.com/{ticker.lower()}-earnings",
            published_at=datetime.now().isoformat(),
            source="Mock News",
            ticker=ticker,
        ),
        NewsItem(
            title=f"Analysts Upgrade {ticker} After Product Launch",
            summary=f"Multiple Wall Street analysts upgraded {ticker} to 'Buy' following a successful product launch event. New features could expand the total addressable market significantly.",
            url=f"https://example.com/{ticker.lower()}-upgrade",
            published_at=datetime.now().isoformat(),
            source="Mock News",
            ticker=ticker,
        ),
        NewsItem(
            title=f"{ticker} Faces Regulatory Scrutiny in EU Market",
            summary=f"Regulators in the European Union have opened an investigation into {ticker}'s market practices. The outcome could result in fines and operational restrictions.",
            url=f"https://example.com/{ticker.lower()}-regulatory",
            published_at=datetime.now().isoformat(),
            source="Mock News",
            ticker=ticker,
        ),
    ]
