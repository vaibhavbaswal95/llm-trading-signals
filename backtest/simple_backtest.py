"""
backtest/simple_backtest.py
============================
Simple backtest of LLM trading signals against historical price data.
⚠️ Educational only — not for real trading.
"""

import json
from datetime import datetime, timedelta
from typing import List, Optional
from dataclasses import dataclass


@dataclass
class Trade:
    date: str
    ticker: str
    direction: str  # BUY or SELL
    price: float
    confidence: float
    pnl_pct: Optional[float] = None  # filled after exit


def backtest_signals(
    ticker: str,
    signals: List[dict],
    holding_days: int = 5,
    initial_capital: float = 100_000,
) -> dict:
    """
    Simple backtest: for each BUY signal, buy and hold for N days.
    
    Args:
        ticker: Stock ticker
        signals: List of signal dicts with 'direction', 'date', 'confidence'
        holding_days: Days to hold each position
        initial_capital: Starting capital in USD
    """
    try:
        import yfinance as yf
        import pandas as pd

        # Fetch historical data
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1y")
        if hist.empty:
            return {"error": f"No price data for {ticker}"}

        trades = []
        total_pnl = 0
        wins = 0
        losses = 0

        for signal in signals:
            direction = signal.get("direction", "HOLD")
            if direction not in ("BUY", "SELL"):
                continue

            date_str = signal.get("date", datetime.now().strftime("%Y-%m-%d"))
            confidence = signal.get("confidence", 0.5)

            # Find entry price (close on signal date)
            try:
                signal_date = pd.Timestamp(date_str)
                entry_idx = hist.index.searchsorted(signal_date)
                if entry_idx >= len(hist):
                    continue
                entry_price = hist.iloc[entry_idx]["Close"]

                # Exit price (N days later)
                exit_idx = min(entry_idx + holding_days, len(hist) - 1)
                exit_price = hist.iloc[exit_idx]["Close"]

                # Calculate P&L
                if direction == "BUY":
                    pnl_pct = (exit_price - entry_price) / entry_price * 100
                else:  # SELL (short)
                    pnl_pct = (entry_price - exit_price) / entry_price * 100

                trade = Trade(
                    date=date_str,
                    ticker=ticker,
                    direction=direction,
                    price=entry_price,
                    confidence=confidence,
                    pnl_pct=pnl_pct,
                )
                trades.append(trade)
                total_pnl += pnl_pct

                if pnl_pct > 0:
                    wins += 1
                else:
                    losses += 1

            except Exception:
                continue

        if not trades:
            return {"error": "No valid trades generated"}

        win_rate = wins / len(trades) if trades else 0
        avg_pnl = total_pnl / len(trades) if trades else 0

        result = {
            "ticker": ticker,
            "total_trades": len(trades),
            "wins": wins,
            "losses": losses,
            "win_rate_pct": win_rate * 100,
            "avg_pnl_pct": avg_pnl,
            "total_pnl_pct": total_pnl,
            "trades": [
                {"date": t.date, "direction": t.direction, "price": round(t.price, 2), "pnl_pct": round(t.pnl_pct, 2)}
                for t in trades
            ],
        }

        print(f"\n=== Backtest Results: {ticker} ===")
        print(f"Total trades  : {result['total_trades']}")
        print(f"Win rate      : {result['win_rate_pct']:.1f}%")
        print(f"Avg P&L/trade : {result['avg_pnl_pct']:+.2f}%")
        print(f"Total P&L     : {result['total_pnl_pct']:+.2f}%")
        print(f"\n⚠️  DISCLAIMER: Educational simulation only. Not real trades.")
        return result

    except ImportError:
        return {"error": "yfinance not installed. Run: pip install yfinance"}


if __name__ == "__main__":
    # Demo with mock signals
    mock_signals = [
        {"direction": "BUY",  "date": (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"), "confidence": 0.8},
        {"direction": "BUY",  "date": (datetime.now() - timedelta(days=20)).strftime("%Y-%m-%d"), "confidence": 0.7},
        {"direction": "SELL", "date": (datetime.now() - timedelta(days=10)).strftime("%Y-%m-%d"), "confidence": 0.6},
    ]

    result = backtest_signals("AAPL", mock_signals, holding_days=5)
    print("\nFull result:", json.dumps(result, indent=2))
