"""
signals/pipeline.py
====================
End-to-end pipeline: news → signals → summary
Usage: python signals/pipeline.py --ticker AAPL
"""

import os
import json
import argparse
from signals.news_fetcher import fetch_yahoo_news, _mock_news
from signals.analyzer import analyze_news_item, aggregate_signals


def run_pipeline(ticker: str, max_articles: int = 5, use_mock: bool = False) -> dict:
    """Run the full pipeline for a ticker."""
    print(f"\n{'='*60}")
    print(f" LLM Trading Signals Pipeline: {ticker}")
    print(f"{'='*60}\n")

    # Step 1: Fetch news
    print("[1/3] Fetching news...")
    if use_mock:
        news_items = _mock_news(ticker)
    else:
        news_items = fetch_yahoo_news(ticker, max_items=max_articles)
    print(f"  → {len(news_items)} articles fetched\n")

    if not news_items:
        print("No news found.")
        return {}

    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  OPENAI_API_KEY not set. Showing news titles only.")
        for i, n in enumerate(news_items, 1):
            print(f"  {i}. {n.title}")
        return {"news_count": len(news_items)}

    # Step 2: Analyze each article
    print("[2/3] Analyzing articles with LLM...")
    analyses = []
    for i, item in enumerate(news_items[:max_articles], 1):
        print(f"  Analyzing [{i}/{min(len(news_items), max_articles)}]: {item.title[:60]}...")
        try:
            analysis = analyze_news_item(item, ticker)
            analyses.append(analysis)
            print(f"  → Signal: {analysis.signal.direction.value} ({analysis.signal.confidence:.0%} confidence)")
        except Exception as e:
            print(f"  → Error: {e}")

    if not analyses:
        return {}

    # Step 3: Aggregate
    print(f"\n[3/3] Aggregating {len(analyses)} signals...")
    try:
        market_sentiment = aggregate_signals(analyses, ticker)
        print(f"\n{'─'*60}")
        print(f" MARKET SENTIMENT FOR {ticker}")
        print(f"{'─'*60}")
        print(f" Overall Sentiment : {market_sentiment.overall_sentiment.value}")
        print(f" Top Signal        : {market_sentiment.top_signal.direction.value} "
              f"({market_sentiment.top_signal.confidence:.0%} conf)")
        print(f" Bull/Bear Ratio   : {market_sentiment.bull_bear_ratio:.2f}")
        print(f" Key Themes        : {', '.join(market_sentiment.key_themes[:3])}")
        print(f"\n Summary: {market_sentiment.summary}")
        print(f"{'─'*60}")
        print("\n⚠️  DISCLAIMER: Educational only. Not financial advice.")

        return market_sentiment.model_dump()
    except Exception as e:
        print(f"Aggregation error: {e}")
        return {}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="LLM Trading Signals")
    parser.add_argument("--ticker", default="AAPL", help="Stock ticker symbol")
    parser.add_argument("--articles", type=int, default=3, help="Max articles to analyze")
    parser.add_argument("--mock", action="store_true", help="Use mock news data")
    parser.add_argument("--output", default=None, help="Save results to JSON file")
    args = parser.parse_args()

    result = run_pipeline(args.ticker, args.articles, args.mock)
    
    if args.output and result:
        with open(args.output, "w") as f:
            json.dump(result, f, indent=2, default=str)
        print(f"\nResults saved to {args.output}")
