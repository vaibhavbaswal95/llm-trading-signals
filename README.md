# 📈 LLM Trading Signals

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

> Generate trading signals from financial news using LLMs — sentiment analysis, event detection, signal generation.

⚠️ **Disclaimer**: This project is for educational purposes only. NOT financial advice. Past signal performance does not guarantee future results. Always do your own research before trading.

---

## 🏗️ Architecture

```
Financial News RSS Feeds
        │
        ▼
  News Fetcher (news_fetcher.py)
        │
        ▼
  LLM Analyzer (analyzer.py)
  [sentiment + signal extraction]
        │
        ▼
  Trading Signals (models.py)
  [BUY/SELL/HOLD + confidence]
        │
        ▼
  Pipeline Summary (pipeline.py)
        │
        ▼
  Backtest (simple_backtest.py)
  [compare vs price data]
```

---

## 🚀 Quickstart

```bash
git clone https://github.com/vaibhavbaswal95/llm-trading-signals
cd llm-trading-signals
pip install -r requirements.txt
export OPENAI_API_KEY="sk-..."

python signals/pipeline.py --ticker AAPL
```

---

## 🧠 What You'll Learn

- How to fetch and parse financial news from RSS feeds
- How to use LLMs for sentiment analysis with structured outputs
- How to generate trading signals from news events
- How to backtest signal performance against price data
