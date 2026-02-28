"""API router for stock data operations."""
from fastapi import APIRouter, HTTPException
from services.data_service import fetch_and_store, load_stock_data, get_asset_categories, resolve_symbol

router = APIRouter(prefix="/api/data", tags=["Data"])


@router.get("/fetch/{symbol}")
async def fetch_data(symbol: str, period: str = "6mo", interval: str = "1d"):
    """Fetch stock/forex/commodity data from yfinance and store in database."""
    try:
        result = fetch_and_store(symbol, period, interval)
        if result["status"] == "no_data":
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/load/{symbol}")
async def load_data(symbol: str, interval: str = "1d"):
    """Load stored data from database."""
    try:
        df = load_stock_data(symbol, interval)
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No stored data for {symbol}. Fetch first.")
        data = df.to_dict(orient="records")
        for row in data:
            if hasattr(row.get("timestamp"), "isoformat"):
                row["timestamp"] = row["timestamp"].isoformat()

        asset = resolve_symbol(symbol)
        return {
            "symbol": symbol.upper(),
            "name": asset["name"],
            "type": asset["type"],
            "count": len(data),
            "data": data,
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/assets")
async def get_assets():
    """Get all available assets grouped by category."""
    return get_asset_categories()
