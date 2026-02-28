"""API router for backtesting."""
from fastapi import APIRouter, HTTPException
from services.data_service import fetch_stock_data
from services.backtest_engine import run_backtest

router = APIRouter(prefix="/api", tags=["Backtest"])


@router.post("/backtest/{symbol}")
async def backtest(
    symbol: str,
    period: str = "1y",
    interval: str = "1d",
    initial_balance: float = 100000.0,
    mode: str = "default",
):
    """Run a backtest on historical data for a symbol."""
    try:
        df = fetch_stock_data(symbol, period, interval)
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")

        result = run_backtest(df, initial_balance=initial_balance, mode=mode)

        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])

        result["symbol"] = symbol.upper()
        result["period"] = period
        result["interval"] = interval
        result["mode"] = mode

        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
