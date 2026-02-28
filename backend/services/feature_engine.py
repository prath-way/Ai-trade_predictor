"""Advanced feature engineering — technical indicators, candlestick patterns, and ML features."""
import pandas as pd
import numpy as np


# ═══════════════════════════════════════════════════════════
# Core Indicators
# ═══════════════════════════════════════════════════════════

def add_sma(df: pd.DataFrame, period: int = 20, col: str = "close") -> pd.DataFrame:
    """Simple Moving Average."""
    df[f"sma_{period}"] = df[col].rolling(window=period).mean()
    return df


def add_ema(df: pd.DataFrame, period: int = 20, col: str = "close") -> pd.DataFrame:
    """Exponential Moving Average."""
    df[f"ema_{period}"] = df[col].ewm(span=period, adjust=False).mean()
    return df


def add_rsi(df: pd.DataFrame, period: int = 14, col: str = "close") -> pd.DataFrame:
    """Relative Strength Index."""
    delta = df[col].diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.rolling(window=period, min_periods=period).mean()
    avg_loss = loss.rolling(window=period, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    df["rsi"] = 100 - (100 / (1 + rs))
    return df


def add_macd(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9, col: str = "close") -> pd.DataFrame:
    """MACD indicator."""
    ema_fast = df[col].ewm(span=fast, adjust=False).mean()
    ema_slow = df[col].ewm(span=slow, adjust=False).mean()
    df["macd"] = ema_fast - ema_slow
    df["macd_signal"] = df["macd"].ewm(span=signal, adjust=False).mean()
    df["macd_hist"] = df["macd"] - df["macd_signal"]
    return df


def add_atr(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """Average True Range."""
    high_low = df["high"] - df["low"]
    high_close = (df["high"] - df["close"].shift()).abs()
    low_close = (df["low"] - df["close"].shift()).abs()
    true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
    df["atr"] = true_range.rolling(window=period).mean()
    return df


def add_volatility(df: pd.DataFrame, period: int = 20, col: str = "close") -> pd.DataFrame:
    """Rolling standard deviation (volatility)."""
    df["volatility"] = df[col].pct_change().rolling(window=period).std()
    return df


def add_lagged_returns(df: pd.DataFrame, lags: list = None, col: str = "close") -> pd.DataFrame:
    """Lagged percentage returns."""
    if lags is None:
        lags = [1, 2, 3, 5, 10]
    for lag in lags:
        df[f"return_lag_{lag}"] = df[col].pct_change(periods=lag)
    return df


# ═══════════════════════════════════════════════════════════
# New Advanced Indicators
# ═══════════════════════════════════════════════════════════

def add_bollinger_bands(df: pd.DataFrame, period: int = 20, std_dev: float = 2.0, col: str = "close") -> pd.DataFrame:
    """Bollinger Bands — upper, lower, %B, bandwidth."""
    sma = df[col].rolling(window=period).mean()
    rolling_std = df[col].rolling(window=period).std()
    df["bb_upper"] = sma + (std_dev * rolling_std)
    df["bb_lower"] = sma - (std_dev * rolling_std)
    df["bb_pct_b"] = (df[col] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"]).replace(0, np.nan)
    df["bb_bandwidth"] = ((df["bb_upper"] - df["bb_lower"]) / sma).replace([np.inf, -np.inf], np.nan)
    return df


def add_stochastic(df: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> pd.DataFrame:
    """Stochastic Oscillator — %K and %D."""
    low_min = df["low"].rolling(window=k_period).min()
    high_max = df["high"].rolling(window=k_period).max()
    df["stoch_k"] = ((df["close"] - low_min) / (high_max - low_min).replace(0, np.nan)) * 100
    df["stoch_d"] = df["stoch_k"].rolling(window=d_period).mean()
    return df


def add_adx(df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
    """Average Directional Index — trend strength."""
    high = df["high"]
    low = df["low"]
    close = df["close"]

    plus_dm = high.diff()
    minus_dm = -low.diff()

    plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
    minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)

    atr_val = (
        pd.concat([
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs()
        ], axis=1).max(axis=1)
    ).rolling(window=period).mean()

    plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr_val.replace(0, np.nan))
    minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr_val.replace(0, np.nan))

    dx = (abs(plus_di - minus_di) / (plus_di + minus_di).replace(0, np.nan)) * 100
    df["adx"] = dx.rolling(window=period).mean()
    df["plus_di"] = plus_di
    df["minus_di"] = minus_di
    return df


def add_obv(df: pd.DataFrame) -> pd.DataFrame:
    """On-Balance Volume."""
    direction = np.sign(df["close"].diff())
    df["obv"] = (direction * df["volume"]).cumsum()
    # Normalized OBV (rate of change)
    df["obv_roc"] = df["obv"].pct_change(periods=10)
    return df


def add_volume_profile(df: pd.DataFrame, period: int = 20) -> pd.DataFrame:
    """Volume relative to moving average."""
    df["volume_sma"] = df["volume"].rolling(window=period).mean()
    df["volume_ratio"] = df["volume"] / df["volume_sma"].replace(0, np.nan)
    return df


def add_price_distance(df: pd.DataFrame) -> pd.DataFrame:
    """Price distance from key moving averages (in %)."""
    if "sma_20" in df.columns:
        df["dist_sma20"] = ((df["close"] - df["sma_20"]) / df["sma_20"]) * 100
    if "sma_50" in df.columns:
        df["dist_sma50"] = ((df["close"] - df["sma_50"]) / df["sma_50"]) * 100
    return df


# ═══════════════════════════════════════════════════════════
# Candlestick Patterns
# ═══════════════════════════════════════════════════════════

def add_candlestick_patterns(df: pd.DataFrame) -> pd.DataFrame:
    """Detect key candlestick patterns (vectorized)."""
    o = df["open"]
    h = df["high"]
    l = df["low"]
    c = df["close"]
    body = c - o
    body_abs = body.abs()
    candle_range = h - l
    upper_shadow = h - pd.concat([o, c], axis=1).max(axis=1)
    lower_shadow = pd.concat([o, c], axis=1).min(axis=1) - l

    # Doji: body < 10% of range
    df["pat_doji"] = (body_abs < 0.1 * candle_range).astype(int)

    # Hammer: lower shadow > 2x body, upper shadow < 30% body, in downtrend
    is_hammer = (lower_shadow > 2 * body_abs) & (upper_shadow < 0.3 * body_abs) & (body_abs > 0)
    df["pat_hammer"] = is_hammer.astype(int)

    # Bullish Engulfing: current body > prev body, current green, prev red
    prev_body = body.shift(1)
    df["pat_bull_engulf"] = (
        (body > 0) &  # Current is green
        (prev_body < 0) &  # Previous was red
        (body_abs > prev_body.abs()) &  # Current body bigger
        (o <= c.shift(1))  # Current open <= prev close
    ).astype(int)

    # Bearish Engulfing: opposite
    df["pat_bear_engulf"] = (
        (body < 0) &
        (prev_body > 0) &
        (body_abs > prev_body.abs()) &
        (o >= c.shift(1))
    ).astype(int)

    # Morning Star (simplified): 3-bar pattern
    body_2ago = body.shift(2)
    body_1ago = body.shift(1)
    df["pat_morning_star"] = (
        (body_2ago < 0) &  # First bar red
        (body_1ago.abs() < body_2ago.abs() * 0.3) &  # Second bar small
        (body > 0) &  # Third bar green
        (c > (o.shift(2) + c.shift(2)) / 2)  # Close above first bar midpoint
    ).astype(int)

    # Shooting Star: upper shadow > 2x body, lower shadow < 30% body
    df["pat_shooting_star"] = (
        (upper_shadow > 2 * body_abs) &
        (lower_shadow < 0.3 * body_abs) &
        (body_abs > 0)
    ).astype(int)

    return df


# ═══════════════════════════════════════════════════════════
# Target
# ═══════════════════════════════════════════════════════════

def add_target(df: pd.DataFrame, col: str = "close") -> pd.DataFrame:
    """Binary target: 1 if next close > current close, else 0."""
    df["target"] = (df[col].shift(-1) > df[col]).astype(int)
    return df


# ═══════════════════════════════════════════════════════════
# Main Builder
# ═══════════════════════════════════════════════════════════

def build_features(df: pd.DataFrame) -> pd.DataFrame:
    """Apply ALL feature engineering steps."""
    df = df.copy()
    df = df.sort_values("timestamp").reset_index(drop=True)

    # Core indicators
    df = add_sma(df, 20)
    df = add_sma(df, 50)
    df = add_ema(df, 12)
    df = add_ema(df, 26)
    df = add_rsi(df, 14)
    df = add_macd(df)
    df = add_atr(df, 14)
    df = add_volatility(df, 20)
    df = add_lagged_returns(df, [1, 2, 3, 5, 10])

    # Advanced indicators
    df = add_bollinger_bands(df, 20)
    df = add_stochastic(df, 14, 3)
    df = add_adx(df, 14)
    df = add_obv(df)
    df = add_volume_profile(df, 20)
    df = add_price_distance(df)

    # Candlestick patterns
    df = add_candlestick_patterns(df)

    # Target
    df = add_target(df)

    # Derived features
    df["price_above_sma50"] = (df["close"] > df["sma_50"]).astype(int)
    df["sma_cross"] = (df["sma_20"] > df["sma_50"]).astype(int)
    df["macd_bullish"] = (df["macd"] > df["macd_signal"]).astype(int)
    df["rsi_oversold"] = (df["rsi"] < 30).astype(int)
    df["rsi_overbought"] = (df["rsi"] > 70).astype(int)
    df["bb_squeeze"] = (df["bb_bandwidth"] < df["bb_bandwidth"].rolling(120).quantile(0.1)).astype(int)
    df["adx_trending"] = (df["adx"] > 25).astype(int)

    return df


# Feature columns for ML models
FEATURE_COLUMNS = [
    # Core
    "sma_20", "sma_50", "rsi", "macd", "macd_signal", "macd_hist",
    "atr", "volatility",
    # Returns
    "return_lag_1", "return_lag_2", "return_lag_3", "return_lag_5", "return_lag_10",
    # Bollinger
    "bb_pct_b", "bb_bandwidth",
    # Stochastic
    "stoch_k", "stoch_d",
    # ADX
    "adx", "plus_di", "minus_di",
    # Volume
    "obv_roc", "volume_ratio",
    # Price distance
    "dist_sma20", "dist_sma50",
    # Patterns
    "pat_doji", "pat_hammer", "pat_bull_engulf", "pat_bear_engulf",
    "pat_morning_star", "pat_shooting_star",
    # Derived
    "price_above_sma50", "sma_cross", "macd_bullish",
    "rsi_oversold", "rsi_overbought", "bb_squeeze", "adx_trending",
]
