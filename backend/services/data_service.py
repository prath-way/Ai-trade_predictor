"""Data service — fetch and store OHLCV data from yfinance. Supports stocks, forex, commodities."""
import yfinance as yf
import pandas as pd
from datetime import datetime
from sqlalchemy import text
from database import sync_engine, get_sync_db
from models import Stock


VALID_INTERVALS = {"1m", "5m", "15m", "1h", "1d", "1wk", "1mo"}
PERIOD_MAP = {
    "1m": "7d",
    "5m": "60d",
    "15m": "60d",
    "1h": "730d",
    "1d": "max",
    "1wk": "max",
    "1mo": "max",
}

# ═══════════════════════════════════════════════════════════
# Asset Registry — Stocks, Forex, Commodities
# ═══════════════════════════════════════════════════════════

ASSET_REGISTRY = {
    # ─── Stocks ──────────────────────────────────────────
    "AAPL": {"name": "Apple Inc.", "type": "stock", "symbol": "AAPL"},
    "MSFT": {"name": "Microsoft Corp.", "type": "stock", "symbol": "MSFT"},
    "GOOGL": {"name": "Alphabet Inc.", "type": "stock", "symbol": "GOOGL"},
    "AMZN": {"name": "Amazon.com Inc.", "type": "stock", "symbol": "AMZN"},
    "TSLA": {"name": "Tesla Inc.", "type": "stock", "symbol": "TSLA"},
    "NVDA": {"name": "NVIDIA Corp.", "type": "stock", "symbol": "NVDA"},
    "META": {"name": "Meta Platforms", "type": "stock", "symbol": "META"},
    "SPY": {"name": "S&P 500 ETF", "type": "etf", "symbol": "SPY"},
    "QQQ": {"name": "Nasdaq 100 ETF", "type": "etf", "symbol": "QQQ"},

    # ─── Forex ───────────────────────────────────────────
    "EURUSD": {"name": "EUR/USD", "type": "forex", "symbol": "EURUSD=X"},
    "GBPUSD": {"name": "GBP/USD", "type": "forex", "symbol": "GBPUSD=X"},
    "USDJPY": {"name": "USD/JPY", "type": "forex", "symbol": "USDJPY=X"},
    "AUDUSD": {"name": "AUD/USD", "type": "forex", "symbol": "AUDUSD=X"},
    "USDCHF": {"name": "USD/CHF", "type": "forex", "symbol": "USDCHF=X"},
    "USDCAD": {"name": "USD/CAD", "type": "forex", "symbol": "USDCAD=X"},
    "USDINR": {"name": "USD/INR", "type": "forex", "symbol": "USDINR=X"},

    # ─── Commodities ─────────────────────────────────────
    "GOLD": {"name": "Gold Futures", "type": "commodity", "symbol": "GC=F"},
    "SILVER": {"name": "Silver Futures", "type": "commodity", "symbol": "SI=F"},
    "CRUDE": {"name": "Crude Oil WTI", "type": "commodity", "symbol": "CL=F"},
    "NGAS": {"name": "Natural Gas", "type": "commodity", "symbol": "NG=F"},
    "COPPER": {"name": "Copper Futures", "type": "commodity", "symbol": "HG=F"},
    "PLATINUM": {"name": "Platinum Futures", "type": "commodity", "symbol": "PL=F"},

    # ─── Crypto ──────────────────────────────────────────
    "BTC": {"name": "Bitcoin USD", "type": "crypto", "symbol": "BTC-USD"},
    "ETH": {"name": "Ethereum USD", "type": "crypto", "symbol": "ETH-USD"},

    # ─── Indices ─────────────────────────────────────────
    "NIFTY": {"name": "Nifty 50", "type": "index", "symbol": "^NSEI"},
    "SENSEX": {"name": "BSE Sensex", "type": "index", "symbol": "^BSESN"},
    "DJI": {"name": "Dow Jones", "type": "index", "symbol": "^DJI"},
}


def resolve_symbol(user_input: str) -> dict:
    """Resolve user input to yfinance symbol and asset info."""
    key = user_input.upper().replace("/", "").replace("=X", "").replace("=F", "").replace("-", "").replace("^", "")

    # Check registry
    if key in ASSET_REGISTRY:
        return ASSET_REGISTRY[key]

    # Direct symbol pass-through (for any yfinance ticker)
    return {
        "name": user_input.upper(),
        "type": "stock",
        "symbol": user_input.upper()
    }


def get_asset_categories() -> dict:
    """Get all assets grouped by category."""
    categories = {}
    for key, info in ASSET_REGISTRY.items():
        asset_type = info["type"]
        if asset_type not in categories:
            categories[asset_type] = []
        categories[asset_type].append({
            "key": key,
            "name": info["name"],
            "symbol": info["symbol"],
        })
    return categories


def fetch_stock_data(symbol: str, period: str = "6mo", interval: str = "1d") -> pd.DataFrame:
    """Fetch OHLCV data from yfinance."""
    if interval not in VALID_INTERVALS:
        interval = "1d"

    # Resolve symbol
    asset = resolve_symbol(symbol)
    yf_symbol = asset["symbol"]

    ticker = yf.Ticker(yf_symbol)
    df = ticker.history(period=period, interval=interval)

    if df.empty:
        return pd.DataFrame()

    df = df.reset_index()

    # Normalize column names
    rename_map = {}
    for col in df.columns:
        lower = col.lower()
        if lower in ("date", "datetime"):
            rename_map[col] = "timestamp"
        else:
            rename_map[col] = lower

    df = df.rename(columns=rename_map)

    # Keep only OHLCV
    keep_cols = ["timestamp", "open", "high", "low", "close", "volume"]
    df = df[[c for c in keep_cols if c in df.columns]]

    # Ensure timestamp is timezone-naive
    if pd.api.types.is_datetime64_any_dtype(df["timestamp"]):
        df["timestamp"] = df["timestamp"].dt.tz_localize(None)

    # For forex/commodity, volume can be 0 — fill with 1 to avoid division issues
    if asset["type"] in ("forex", "commodity", "crypto"):
        df["volume"] = df["volume"].replace(0, 1)

    df["symbol"] = symbol.upper()
    df["interval"] = interval

    return df


def store_stock_data(df: pd.DataFrame, symbol: str, interval: str = "1d"):
    """Store OHLCV data in the database, replacing existing data for this symbol+interval."""
    if df.empty:
        return 0

    db = get_sync_db()
    try:
        db.execute(
            text("DELETE FROM stocks WHERE symbol = :symbol AND interval = :interval"),
            {"symbol": symbol.upper(), "interval": interval}
        )
        db.commit()

        records = df.to_dict("records")
        for record in records:
            stock = Stock(
                symbol=record.get("symbol", symbol.upper()),
                timestamp=record["timestamp"],
                open=float(record["open"]),
                high=float(record["high"]),
                low=float(record["low"]),
                close=float(record["close"]),
                volume=float(record["volume"]),
                interval=record.get("interval", interval),
            )
            db.add(stock)

        db.commit()
        return len(records)
    except Exception as e:
        db.rollback()
        raise e
    finally:
        db.close()


def load_stock_data(symbol: str, interval: str = "1d") -> pd.DataFrame:
    """Load OHLCV data from the database as a DataFrame."""
    query = text(
        "SELECT timestamp, open, high, low, close, volume "
        "FROM stocks WHERE symbol = :symbol AND interval = :interval "
        "ORDER BY timestamp"
    )
    df = pd.read_sql(query, sync_engine, params={"symbol": symbol.upper(), "interval": interval})

    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df


def fetch_and_store(symbol: str, period: str = "6mo", interval: str = "1d") -> dict:
    """Convenience: fetch from yfinance and store in DB."""
    asset = resolve_symbol(symbol)
    df = fetch_stock_data(symbol, period, interval)
    if df.empty:
        return {"symbol": symbol, "count": 0, "status": "no_data"}

    count = store_stock_data(df, symbol, interval)
    return {
        "symbol": symbol.upper(),
        "name": asset["name"],
        "type": asset["type"],
        "count": count,
        "interval": interval,
        "status": "ok",
    }
