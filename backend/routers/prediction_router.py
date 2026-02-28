"""API router for ML predictions."""
from fastapi import APIRouter, HTTPException
from datetime import datetime
from services.data_service import fetch_stock_data
from services.ml_model import predictor

router = APIRouter(prefix="/api", tags=["Prediction"])


@router.post("/predict/{symbol}")
async def predict(symbol: str, period: str = "1y", interval: str = "1d"):
    """Train model (if needed) and predict stock direction."""
    try:
        # Fetch fresh data
        df = fetch_stock_data(symbol, period, interval)
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")

        # Train if not trained
        if not predictor.is_trained:
            metrics = predictor.train(df)

        # Predict
        result = predictor.predict(df)
        result["symbol"] = symbol.upper()
        result["timestamp"] = datetime.utcnow().isoformat()

        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train/{symbol}")
async def train(symbol: str, period: str = "2y", interval: str = "1d"):
    """Force re-train models on a symbol's data."""
    try:
        df = fetch_stock_data(symbol, period, interval)
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")

        metrics = predictor.train(df)
        predictor.save(symbol)

        return {
            "symbol": symbol.upper(),
            "status": "trained",
            "metrics": metrics,
            "timestamp": datetime.utcnow().isoformat(),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/model/metrics")
async def model_metrics():
    """Get current model metrics."""
    if not predictor.metrics:
        return {"status": "no_model_trained", "metrics": {}}
    return {"status": "ok", "metrics": predictor.metrics}
