"""Advanced signal generation — multi-factor confluence, sentiment-boosted, volatility-adaptive."""
from config import settings


# Confluence scoring weights
CONFLUENCE_WEIGHTS = {
    "probability": 2.0,      # ML model probability
    "rsi_signal": 1.5,       # RSI oversold/overbought
    "trend_alignment": 1.5,  # Price above SMA 50 + SMA cross
    "macd_signal": 1.0,      # MACD bullish crossover
    "adx_trend": 1.0,        # Strong trend (ADX > 25)
    "bb_signal": 1.0,        # Bollinger Band position
    "stochastic": 1.0,       # Stochastic oversold
    "volume": 0.8,           # Volume confirmation
    "candlestick": 0.8,      # Candlestick pattern
    "sentiment": 1.2,        # News sentiment
    "model_agreement": 1.0,  # Model agreement score
}


def generate_signal(prediction: dict, account_balance: float = None, mode: str = "default",
                    sentiment: dict = None) -> dict:
    """
    Generate a trading signal using multi-factor confluence scoring.
    
    Each factor contributes to a confluence score.
    Higher confluence = stronger signal.
    """
    if account_balance is None:
        account_balance = settings.DEFAULT_ACCOUNT_BALANCE

    prob = prediction["probability"]
    features = prediction["latest_features"]
    close = features["close"]
    rsi = features.get("rsi", 50)
    atr = features.get("atr", 0)
    sma_50 = features.get("sma_50", close)
    adx = features.get("adx", 0)
    bb_pct_b = features.get("bb_pct_b", 0.5)
    stoch_k = features.get("stoch_k", 50)
    volume_ratio = features.get("volume_ratio", 1)
    model_agreement = prediction.get("model_agreement", 50)
    wf_reliable = prediction.get("walk_forward_reliable", True)

    # Mode-based threshold
    thresholds = {
        "aggressive": settings.PREDICTION_THRESHOLD_AGGRESSIVE,
        "conservative": settings.PREDICTION_THRESHOLD_CONSERVATIVE,
        "default": settings.PREDICTION_THRESHOLD_DEFAULT,
    }
    threshold = thresholds.get(mode, settings.PREDICTION_THRESHOLD_DEFAULT)

    # ═══════════════════════════════════════════════════════
    # Multi-Factor Confluence Scoring
    # ═══════════════════════════════════════════════════════

    confluence_score = 0
    max_score = sum(CONFLUENCE_WEIGHTS.values())
    factors = {}

    # 1. ML Probability
    if prob >= threshold:
        confluence_score += CONFLUENCE_WEIGHTS["probability"]
        factors["probability"] = f"✅ {prob:.1f}% > {threshold}%"
    else:
        factors["probability"] = f"❌ {prob:.1f}% < {threshold}%"

    # 2. RSI signal
    if mode == "aggressive":
        rsi_buy = rsi < 50
        rsi_sell = rsi > 65
    elif mode == "conservative":
        rsi_buy = rsi < 35
        rsi_sell = rsi > 75
    else:
        rsi_buy = rsi < 40
        rsi_sell = rsi > 70

    if rsi_buy:
        confluence_score += CONFLUENCE_WEIGHTS["rsi_signal"]
        factors["rsi"] = f"✅ RSI {rsi:.1f} (oversold zone)"
    elif rsi_sell:
        factors["rsi"] = f"🔴 RSI {rsi:.1f} (overbought)"
    else:
        factors["rsi"] = f"➖ RSI {rsi:.1f} (neutral)"

    # 3. Trend alignment (price above SMA50)
    if close > sma_50:
        confluence_score += CONFLUENCE_WEIGHTS["trend_alignment"]
        factors["trend"] = f"✅ Price above SMA 50"
    else:
        factors["trend"] = f"❌ Price below SMA 50"

    # 4. MACD bullish
    macd_val = features.get("macd", 0)
    if macd_val > 0:
        confluence_score += CONFLUENCE_WEIGHTS["macd_signal"]
        factors["macd"] = f"✅ MACD bullish"
    else:
        factors["macd"] = f"❌ MACD bearish"

    # 5. ADX trend strength
    if adx > 25:
        confluence_score += CONFLUENCE_WEIGHTS["adx_trend"]
        factors["adx"] = f"✅ ADX {adx:.1f} (trending)"
    else:
        factors["adx"] = f"➖ ADX {adx:.1f} (ranging)"

    # 6. Bollinger Band position
    if bb_pct_b < 0.2:  # Near lower band = potential bounce
        confluence_score += CONFLUENCE_WEIGHTS["bb_signal"]
        factors["bollinger"] = f"✅ %B {bb_pct_b:.2f} (near lower band)"
    elif bb_pct_b > 0.8:
        factors["bollinger"] = f"🔴 %B {bb_pct_b:.2f} (near upper band)"
    else:
        factors["bollinger"] = f"➖ %B {bb_pct_b:.2f} (mid-range)"

    # 7. Stochastic
    if stoch_k < 20:
        confluence_score += CONFLUENCE_WEIGHTS["stochastic"]
        factors["stochastic"] = f"✅ Stoch %K {stoch_k:.1f} (oversold)"
    elif stoch_k > 80:
        factors["stochastic"] = f"🔴 Stoch %K {stoch_k:.1f} (overbought)"
    else:
        factors["stochastic"] = f"➖ Stoch %K {stoch_k:.1f} (neutral)"

    # 8. Volume confirmation
    if volume_ratio > 1.2:
        confluence_score += CONFLUENCE_WEIGHTS["volume"]
        factors["volume"] = f"✅ Volume {volume_ratio:.1f}x average"
    else:
        factors["volume"] = f"➖ Volume {volume_ratio:.1f}x average"

    # 9. Model agreement
    if model_agreement > 70:
        confluence_score += CONFLUENCE_WEIGHTS["model_agreement"]
        factors["agreement"] = f"✅ Models agree ({model_agreement:.0f}%)"
    else:
        factors["agreement"] = f"➖ Models disagree ({model_agreement:.0f}%)"

    # 10. Sentiment
    sentiment_score = 0
    if sentiment and sentiment.get("score", 0) != 0:
        sent = sentiment["score"]
        if sent > 0.2:
            confluence_score += CONFLUENCE_WEIGHTS["sentiment"]
            sentiment_score = sent
            factors["sentiment"] = f"✅ Bullish sentiment ({sent:.2f})"
        elif sent < -0.2:
            sentiment_score = sent
            factors["sentiment"] = f"🔴 Bearish sentiment ({sent:.2f})"
        else:
            factors["sentiment"] = f"➖ Neutral sentiment ({sent:.2f})"
    else:
        factors["sentiment"] = "➖ No sentiment data"

    # ═══════════════════════════════════════════════════════
    # Signal Decision
    # ═══════════════════════════════════════════════════════

    confluence_pct = (confluence_score / max_score) * 100

    # Require different confluence thresholds per mode
    confluence_thresholds = {
        "aggressive": 40,
        "default": 55,
        "conservative": 70,
    }
    required_confluence = confluence_thresholds.get(mode, 55)

    # Walk-forward reliability gate
    if not wf_reliable:
        required_confluence += 15  # Raise the bar if model isn't reliable

    if confluence_pct >= required_confluence and prob > 50:
        signal = "BUY"
    elif prob < 35 and rsi_sell:
        signal = "SELL"
    else:
        signal = "HOLD"

    # ═══════════════════════════════════════════════════════
    # Volatility-Adaptive Stop Loss & Take Profit
    # ═══════════════════════════════════════════════════════

    # Dynamic ATR multiplier based on volatility regime
    volatility = features.get("volatility", 0.02)
    if volatility and volatility > 0:
        if volatility > 0.03:  # High volatility
            atr_mult = 2.0
            rr_ratio = 2.5
        elif volatility < 0.01:  # Low volatility
            atr_mult = 1.0
            rr_ratio = 1.5
        else:  # Normal
            atr_mult = settings.STOP_LOSS_ATR_MULTIPLIER
            rr_ratio = settings.RISK_REWARD_RATIO
    else:
        atr_mult = settings.STOP_LOSS_ATR_MULTIPLIER
        rr_ratio = settings.RISK_REWARD_RATIO

    risk_per_share = atr_mult * atr if atr > 0 else close * 0.02
    stop_loss = round(close - risk_per_share, 2)
    take_profit = round(close + (rr_ratio * risk_per_share), 2)

    # Position sizing: risk 1% of account
    risk_amount = account_balance * (settings.RISK_PER_TRADE_PCT / 100)
    if risk_per_share > 0:
        position_size = round(risk_amount / risk_per_share, 2)
    else:
        position_size = 0

    return {
        "signal": signal,
        "entry_price": round(close, 2),
        "stop_loss": stop_loss,
        "take_profit": take_profit,
        "position_size": position_size,
        "risk_amount": round(risk_amount, 2),
        "probability": prob,
        "confluence_score": round(confluence_pct, 1),
        "confluence_factors": factors,
        "rsi": round(rsi, 2),
        "atr": round(atr, 4),
        "adx": round(adx, 2),
        "sentiment": sentiment_score if sentiment else 0,
        "model_agreement": round(model_agreement, 1),
        "mode": mode,
        "volatility_regime": "high" if volatility and volatility > 0.03 else "low" if volatility and volatility < 0.01 else "normal",
    }
