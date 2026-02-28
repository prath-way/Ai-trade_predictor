"""News sentiment analysis service — uses free APIs with keyword fallback."""
import os
import re
import httpx
from datetime import datetime, timedelta
from typing import Optional

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY", "")

# Keyword sentiment dictionaries
BULLISH_KEYWORDS = [
    "surge", "soar", "rally", "bullish", "upgrade", "beat expectations",
    "record high", "breakout", "growth", "strong earnings", "buy",
    "outperform", "positive", "optimistic", "recovery", "momentum",
    "upbeat", "gains", "profit", "revenue beat", "all-time high",
    "expansion", "stimulus", "dovish", "rate cut", "green",
]

BEARISH_KEYWORDS = [
    "crash", "plunge", "selloff", "bearish", "downgrade", "miss expectations",
    "record low", "breakdown", "decline", "weak earnings", "sell",
    "underperform", "negative", "pessimistic", "recession", "slowdown",
    "warning", "losses", "deficit", "layoffs", "bankrupt",
    "contraction", "hawkish", "rate hike", "red", "crisis",
]

# Asset-specific context mapping
ASSET_KEYWORDS = {
    "GC=F": ["gold", "precious metals", "safe haven", "inflation hedge"],
    "SI=F": ["silver", "precious metals", "industrial metals"],
    "CL=F": ["crude oil", "petroleum", "opec", "oil prices", "energy"],
    "EURUSD=X": ["euro", "european central bank", "ecb", "eurozone"],
    "GBPUSD=X": ["british pound", "bank of england", "boe", "brexit"],
    "USDJPY=X": ["japanese yen", "bank of japan", "boj"],
    "BTC-USD": ["bitcoin", "crypto", "cryptocurrency", "blockchain"],
}


async def fetch_finnhub_sentiment(symbol: str) -> Optional[dict]:
    """Fetch sentiment from Finnhub API (free tier: 60 calls/min)."""
    if not FINNHUB_API_KEY:
        return None

    # Map forex/commodity symbols to searchable terms
    search_term = symbol.replace("=X", "").replace("=F", "")
    if symbol in ASSET_KEYWORDS:
        search_term = ASSET_KEYWORDS[symbol][0]

    try:
        today = datetime.now().strftime("%Y-%m-%d")
        week_ago = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")

        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.get(
                "https://finnhub.io/api/v1/company-news",
                params={
                    "symbol": search_term,
                    "from": week_ago,
                    "to": today,
                    "token": FINNHUB_API_KEY,
                }
            )

            if resp.status_code == 200:
                articles = resp.json()
                if articles:
                    return _analyze_articles(articles)
    except Exception:
        pass

    return None


def _analyze_articles(articles: list) -> dict:
    """Analyze a list of news articles for sentiment."""
    total_score = 0
    count = 0

    for article in articles[:20]:  # Limit to 20 articles
        headline = (article.get("headline", "") + " " + article.get("summary", "")).lower()
        score = _keyword_score(headline)
        total_score += score
        count += 1

    if count == 0:
        return {"score": 0, "label": "neutral", "articles_analyzed": 0}

    avg_score = total_score / count

    if avg_score > 0.2:
        label = "bullish"
    elif avg_score < -0.2:
        label = "bearish"
    else:
        label = "neutral"

    return {
        "score": round(avg_score, 3),
        "label": label,
        "articles_analyzed": count,
    }


def _keyword_score(text: str) -> float:
    """Score a text snippet using keyword matching. Returns -1 to +1."""
    if not text:
        return 0

    bullish_count = sum(1 for kw in BULLISH_KEYWORDS if kw in text)
    bearish_count = sum(1 for kw in BEARISH_KEYWORDS if kw in text)

    total = bullish_count + bearish_count
    if total == 0:
        return 0

    return (bullish_count - bearish_count) / total


def get_keyword_sentiment(symbol: str, headlines: list = None) -> dict:
    """
    Fallback keyword-based sentiment when no API key available.
    Generates a simulated sentiment from asset context.
    """
    if headlines:
        combined = " ".join(headlines).lower()
        score = _keyword_score(combined)
    else:
        # Without headlines, return neutral
        score = 0.0

    if score > 0.2:
        label = "bullish"
    elif score < -0.2:
        label = "bearish"
    else:
        label = "neutral"

    return {
        "score": round(score, 3),
        "label": label,
        "source": "keyword_analysis",
        "symbol": symbol,
    }


async def get_sentiment(symbol: str) -> dict:
    """Get sentiment from best available source."""
    # Try Finnhub first
    result = await fetch_finnhub_sentiment(symbol)
    if result:
        result["source"] = "finnhub"
        result["symbol"] = symbol
        return result

    # Fallback to keyword analysis
    return get_keyword_sentiment(symbol)
