"""
signals/models.py
=================
Pydantic models for trading signals pipeline.
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class SignalDirection(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class SentimentScore(str, Enum):
    VERY_BULLISH = "very_bullish"
    BULLISH = "bullish"
    NEUTRAL = "neutral"
    BEARISH = "bearish"
    VERY_BEARISH = "very_bearish"


class NewsItem(BaseModel):
    title: str
    summary: str
    url: str
    published_at: Optional[str] = None
    source: str = "unknown"
    ticker: Optional[str] = None


class TradingSignal(BaseModel):
    direction: SignalDirection
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score 0-1")
    time_horizon: str = Field(..., description="Expected time horizon: short/medium/long term")
    price_impact_pct: float = Field(..., description="Expected price impact percentage")
    reasoning: str = Field(..., description="Key reason for this signal")
    risk_level: str = Field(..., description="low/medium/high")


class NewsAnalysis(BaseModel):
    ticker: str
    news_title: str
    sentiment: SentimentScore
    signal: TradingSignal
    key_events: List[str] = Field(..., description="2-4 key events extracted from the news")
    catalysts: List[str] = Field(..., description="Positive or negative catalysts identified")
    risks: List[str] = Field(..., description="Key risks to the signal")
    summary: str


class MarketSentiment(BaseModel):
    ticker: str
    overall_sentiment: SentimentScore
    bull_bear_ratio: float = Field(..., ge=0, le=1, description="0=full bear, 1=full bull")
    top_signal: TradingSignal
    total_articles_analyzed: int
    bullish_count: int
    bearish_count: int
    neutral_count: int
    key_themes: List[str] = Field(..., description="Top 3-5 themes across all news")
    summary: str
