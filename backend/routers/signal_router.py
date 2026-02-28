"""API router for signal generation and risk management."""
from fastapi import APIRouter, HTTPException
from datetime import datetime
from services.data_service import fetch_stock_data, resolve_symbol
from services.ml_model import predictor
from services.signal_engine import generate_signal
from services.risk_manager import risk_manager
from services.sentiment_service import get_sentiment

router = APIRouter(prefix="/api", tags=["Signals"])


@router.post("/signal/{symbol}")
async def get_signal(symbol: str, mode: str = "default", balance: float = None):
    """Generate a trading signal with multi-factor confluence scoring."""
    try:
        # Resolve symbol
        asset = resolve_symbol(symbol)

        # Fetch data
        df = fetch_stock_data(symbol, period="1y", interval="1d")
        if df.empty:
            raise HTTPException(status_code=404, detail=f"No data found for {symbol}")

        # Ensure model is trained
        if not predictor.is_trained:
            predictor.train(df)

        # Get prediction
        prediction = predictor.predict(df)

        # Get sentiment
        try:
            sentiment = await get_sentiment(asset["symbol"])
        except Exception:
            sentiment = None

        # Check risk management
        can_trade, reason = risk_manager.can_trade()

        # Generate signal with confluence scoring
        signal = generate_signal(prediction, account_balance=balance, mode=mode, sentiment=sentiment)
        signal["symbol"] = symbol.upper()
        signal["asset_name"] = asset["name"]
        signal["asset_type"] = asset["type"]
        signal["timestamp"] = datetime.utcnow().isoformat()
        signal["risk_check"] = {"allowed": can_trade, "reason": reason}

        # Add sentiment details
        if sentiment:
            signal["sentiment_details"] = sentiment

        # If risk manager says no, override signal to HOLD
        if not can_trade:
            signal["signal"] = "HOLD"
            signal["risk_override"] = True

        return signal
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/risk/status")
async def risk_status():
    """Get current risk management status."""
    return risk_manager.get_status()
