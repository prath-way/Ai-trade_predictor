"""Vectorized backtesting engine."""
import numpy as np
import pandas as pd
from services.feature_engine import build_features
from config import settings


def run_backtest(
    df: pd.DataFrame,
    initial_balance: float = 100000.0,
    mode: str = "default",
    transaction_cost_pct: float = None,
    slippage_pct: float = None,
) -> dict:
    """
    Run vectorized backtest on historical data.
    
    Returns metrics + equity curve + trade list.
    """
    if transaction_cost_pct is None:
        transaction_cost_pct = settings.TRANSACTION_COST_PCT
    if slippage_pct is None:
        slippage_pct = settings.SLIPPAGE_PCT

    # Build features
    df = build_features(df)
    df = df.dropna().reset_index(drop=True)

    if len(df) < 60:
        return {"error": "Not enough data for backtesting (need at least 60 data points)"}

    # Thresholds based on mode
    thresholds = {
        "aggressive": settings.PREDICTION_THRESHOLD_AGGRESSIVE,
        "conservative": settings.PREDICTION_THRESHOLD_CONSERVATIVE,
        "default": settings.PREDICTION_THRESHOLD_DEFAULT,
    }
    # For backtesting we use a simpler signal: target prediction with indicator filters
    # Since we have the actual target, we simulate model accuracy by using feature-based rules

    close = df["close"].values
    rsi = df["rsi"].values
    sma_50 = df["sma_50"].values
    atr = df["atr"].values
    target = df["target"].values

    n = len(df)

    # Vectorized signal generation
    rsi_threshold = 50 if mode == "aggressive" else 40
    prob_threshold = thresholds.get(mode, 70)

    # Simulated probability based on feature alignment
    prob_score = np.zeros(n)
    prob_score += (rsi < rsi_threshold) * 25
    prob_score += (close > sma_50) * 25
    prob_score += (df["macd"].values > df["macd_signal"].values) * 25
    prob_score += (df["sma_20"].values > sma_50) * 25

    # Entry signals
    entries = (prob_score >= prob_threshold) & (rsi < rsi_threshold) & (close > sma_50)

    # Calculate stop loss and take profit for all entries
    risk_per_share = settings.STOP_LOSS_ATR_MULTIPLIER * atr
    stop_loss = close - risk_per_share
    take_profit = close + (settings.RISK_REWARD_RATIO * risk_per_share)

    # Position sizing
    risk_amount = initial_balance * (settings.RISK_PER_TRADE_PCT / 100)

    # Simulate trades
    balance = initial_balance
    equity_curve = [{"index": 0, "balance": balance, "timestamp": str(df["timestamp"].iloc[0])}]
    trades = []

    in_trade = False
    entry_idx = 0
    entry_price = 0
    sl = 0
    tp = 0
    pos_size = 0

    for i in range(n - 1):
        if not in_trade and entries[i] and risk_per_share[i] > 0:
            # Enter trade
            in_trade = True
            entry_idx = i
            entry_price = close[i] * (1 + slippage_pct / 100)  # Slippage on entry
            sl = stop_loss[i]
            tp = take_profit[i]
            pos_size = min(risk_amount / risk_per_share[i], balance / entry_price)
            pos_size = max(1, int(pos_size))

        elif in_trade:
            # Check exit conditions
            current_low = df["low"].values[i]
            current_high = df["high"].values[i]
            current_close = close[i]

            exit_price = None
            result = None

            if current_low <= sl:
                # Stop loss hit
                exit_price = sl * (1 - slippage_pct / 100)
                result = "loss"
            elif current_high >= tp:
                # Take profit hit
                exit_price = tp * (1 - slippage_pct / 100)
                result = "win"
            elif i - entry_idx >= 10:
                # Time-based exit (max 10 bars)
                exit_price = current_close * (1 - slippage_pct / 100)
                result = "win" if exit_price > entry_price else "loss"

            if exit_price is not None:
                # Calculate PnL
                pnl = (exit_price - entry_price) * pos_size
                # Transaction costs
                cost = (entry_price + exit_price) * pos_size * (transaction_cost_pct / 100)
                pnl -= cost

                balance += pnl
                in_trade = False

                trades.append({
                    "entry_idx": int(entry_idx),
                    "exit_idx": int(i),
                    "entry_price": round(entry_price, 2),
                    "exit_price": round(exit_price, 2),
                    "stop_loss": round(sl, 2),
                    "take_profit": round(tp, 2),
                    "position_size": int(pos_size),
                    "pnl": round(pnl, 2),
                    "result": result,
                    "entry_time": str(df["timestamp"].iloc[entry_idx]),
                    "exit_time": str(df["timestamp"].iloc[i]),
                })

        equity_curve.append({
            "index": i + 1,
            "balance": round(balance, 2),
            "timestamp": str(df["timestamp"].iloc[i + 1]) if i + 1 < n else str(df["timestamp"].iloc[i]),
        })

    # Calculate metrics
    if not trades:
        return {
            "metrics": _empty_metrics(initial_balance),
            "equity_curve": equity_curve,
            "trades": [],
        }

    pnls = np.array([t["pnl"] for t in trades])
    wins = pnls[pnls > 0]
    losses = pnls[pnls <= 0]

    total_trades = len(trades)
    winning = len(wins)
    losing = len(losses)
    win_rate = (winning / total_trades) * 100 if total_trades > 0 else 0

    # Sharpe ratio (annualized, assuming daily)
    if len(pnls) > 1 and np.std(pnls) > 0:
        sharpe = (np.mean(pnls) / np.std(pnls)) * np.sqrt(252)
    else:
        sharpe = 0.0

    # Max drawdown
    equity = np.array([e["balance"] for e in equity_curve])
    peak = np.maximum.accumulate(equity)
    drawdown = (peak - equity) / peak * 100
    max_dd = np.max(drawdown) if len(drawdown) > 0 else 0.0

    # Profit factor
    gross_profit = np.sum(wins) if len(wins) > 0 else 0
    gross_loss = abs(np.sum(losses)) if len(losses) > 0 else 1
    profit_factor = gross_profit / gross_loss if gross_loss > 0 else 0

    metrics = {
        "total_trades": total_trades,
        "winning_trades": winning,
        "losing_trades": losing,
        "win_rate": round(win_rate, 2),
        "total_pnl": round(float(np.sum(pnls)), 2),
        "sharpe_ratio": round(float(sharpe), 2),
        "max_drawdown": round(float(max_dd), 2),
        "profit_factor": round(float(profit_factor), 2),
        "avg_win": round(float(np.mean(wins)), 2) if len(wins) > 0 else 0,
        "avg_loss": round(float(np.mean(losses)), 2) if len(losses) > 0 else 0,
        "final_balance": round(balance, 2),
    }

    return {
        "metrics": metrics,
        "equity_curve": equity_curve,
        "trades": trades,
    }


def _empty_metrics(initial_balance: float) -> dict:
    return {
        "total_trades": 0,
        "winning_trades": 0,
        "losing_trades": 0,
        "win_rate": 0,
        "total_pnl": 0,
        "sharpe_ratio": 0,
        "max_drawdown": 0,
        "profit_factor": 0,
        "avg_win": 0,
        "avg_loss": 0,
        "final_balance": initial_balance,
    }
