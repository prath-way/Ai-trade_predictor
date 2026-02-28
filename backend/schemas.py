"""Pydantic schemas for API request/response validation."""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# ─── Stock Data ────────────────────────────────────────

class StockDataRequest(BaseModel):
    symbol: str
    period: str = "6mo"
    interval: str = "1d"


class StockDataPoint(BaseModel):
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: float


class StockDataResponse(BaseModel):
    symbol: str
    count: int
    data: List[StockDataPoint]


# ─── Prediction ────────────────────────────────────────

class PredictionRequest(BaseModel):
    symbol: str
    mode: str = "default"  # aggressive, conservative, default


class PredictionResponse(BaseModel):
    symbol: str
    probability: float
    direction: str  # "UP" or "DOWN"
    confidence: str  # "HIGH", "MEDIUM", "LOW"
    model_scores: dict
    timestamp: str


# ─── Signal ────────────────────────────────────────────

class SignalResponse(BaseModel):
    symbol: str
    signal: str  # "BUY", "SELL", "HOLD"
    entry_price: float
    stop_loss: float
    take_profit: float
    position_size: float
    risk_amount: float
    probability: float
    rsi: float
    atr: float
    mode: str
    timestamp: str


# ─── Backtest ──────────────────────────────────────────

class BacktestRequest(BaseModel):
    symbol: str
    period: str = "1y"
    interval: str = "1d"
    initial_balance: float = 100000.0
    mode: str = "default"


class BacktestMetrics(BaseModel):
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    total_pnl: float
    sharpe_ratio: float
    max_drawdown: float
    profit_factor: float
    avg_win: float
    avg_loss: float
    final_balance: float


class BacktestResponse(BaseModel):
    symbol: str
    metrics: BacktestMetrics
    equity_curve: List[dict]
    trades: List[dict]


# ─── Risk ──────────────────────────────────────────────

class RiskStatus(BaseModel):
    trades_today: int
    max_trades_per_day: int
    daily_pnl: float
    daily_loss_limit: float
    current_drawdown: float
    max_drawdown_limit: float
    trading_enabled: bool
    reason: Optional[str] = None


# ─── Health ────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    name: str
