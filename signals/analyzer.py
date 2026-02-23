"""
signals/analyzer.py
====================
LLM-based sentiment and signal extraction using structured outputs.
"""

import os
from typing import List
import instructor
from openai import OpenAI
from signals.models import NewsItem, NewsAnalysis, MarketSentiment


client = instructor.from_openai(OpenAI())


def analyze_news_item(news: NewsItem, ticker: str) -> NewsAnalysis:
    """
    Analyze a single news item and extract a trading signal.
    Uses structured output via Instructor + Pydantic.
    """
    prompt = f"""
Analyze this financial news article for {ticker} and extract a trading signal.

Title: {news.title}
Summary: {news.summary}
Source: {news.source}

Provide: sentiment, signal direction (BUY/SELL/HOLD), confidence, and key analysis.
Remember: This is educational. Real trading involves many more factors.
"""
    return client.chat.completions.create(
        model="gpt-4o-mini",
        response_model=NewsAnalysis,
        messages=[
            {"role": "system", "content": "You are a financial analyst. Extract structured trading signals from news. Be objective and consider risks."},
            {"role": "user", "content": prompt},
        ],
    )


def aggregate_signals(analyses: List[NewsAnalysis], ticker: str) -> MarketSentiment:
    """
    Aggregate multiple news analyses into an overall market sentiment.
    """
    # Count sentiments
    from signals.models import SentimentScore
    bullish_sentiments = {SentimentScore.VERY_BULLISH, SentimentScore.BULLISH}
    bearish_sentiments = {SentimentScore.VERY_BEARISH, SentimentScore.BEARISH}

    bullish = sum(1 for a in analyses if a.sentiment in bullish_sentiments)
    bearish = sum(1 for a in analyses if a.sentiment in bearish_sentiments)
    neutral = len(analyses) - bullish - bearish

    # Build summary text for LLM
    summaries = "\n".join(f"- {a.summary}" for a in analyses)

    return client.chat.completions.create(
        model="gpt-4o-mini",
        response_model=MarketSentiment,
        messages=[
            {"role": "system", "content": "Aggregate financial news analyses into an overall market sentiment."},
            {"role": "user", "content": f"""
Ticker: {ticker}
Total articles: {len(analyses)}
Bullish: {bullish}, Bearish: {bearish}, Neutral: {neutral}

Article summaries:
{summaries}

Provide an aggregate sentiment and top trading signal.
"""},
        ],
    )
