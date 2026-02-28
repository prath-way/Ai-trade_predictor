"""Risk management module — trade limits, daily loss caps, drawdown protection."""
from datetime import datetime, date
from config import settings
from sqlalchemy import text
from database import get_sync_db


class RiskManager:
    """Enforces risk management rules."""

    def __init__(self):
        self.account_balance = settings.DEFAULT_ACCOUNT_BALANCE
        self.peak_balance = self.account_balance
        self.daily_pnl = 0.0
        self.trades_today = 0
        self.current_date = date.today()
        self.trading_enabled = True
        self.disable_reason = None

    def reset_daily(self):
        """Reset daily counters if new day."""
        today = date.today()
        if today != self.current_date:
            self.current_date = today
            self.daily_pnl = 0.0
            self.trades_today = 0
            # Re-enable trading on new day (unless drawdown still too high)
            drawdown_pct = self._calc_drawdown()
            if drawdown_pct < settings.MAX_DRAWDOWN_PCT:
                self.trading_enabled = True
                self.disable_reason = None

    def can_trade(self) -> tuple:
        """Check if a new trade is allowed. Returns (allowed, reason)."""
        self.reset_daily()

        # Check max trades per day
        if self.trades_today >= settings.MAX_TRADES_PER_DAY:
            return False, f"Max {settings.MAX_TRADES_PER_DAY} trades per day reached"

        # Check daily loss cap
        daily_loss_limit = self.account_balance * (settings.MAX_DAILY_LOSS_PCT / 100)
        if abs(self.daily_pnl) >= daily_loss_limit and self.daily_pnl < 0:
            self.trading_enabled = False
            self.disable_reason = f"Daily loss cap ({settings.MAX_DAILY_LOSS_PCT}%) reached"
            return False, self.disable_reason

        # Check drawdown
        drawdown_pct = self._calc_drawdown()
        if drawdown_pct >= settings.MAX_DRAWDOWN_PCT:
            self.trading_enabled = False
            self.disable_reason = f"Max drawdown ({settings.MAX_DRAWDOWN_PCT}%) exceeded"
            return False, self.disable_reason

        if not self.trading_enabled:
            return False, self.disable_reason or "Trading disabled"

        return True, "OK"

    def record_trade(self, pnl: float):
        """Record a completed trade."""
        self.trades_today += 1
        self.daily_pnl += pnl
        self.account_balance += pnl

        if self.account_balance > self.peak_balance:
            self.peak_balance = self.account_balance

    def _calc_drawdown(self) -> float:
        """Calculate current drawdown percentage from peak."""
        if self.peak_balance <= 0:
            return 0.0
        return ((self.peak_balance - self.account_balance) / self.peak_balance) * 100

    def get_status(self) -> dict:
        """Return current risk management status."""
        self.reset_daily()
        daily_loss_limit = self.account_balance * (settings.MAX_DAILY_LOSS_PCT / 100)
        can, reason = self.can_trade()

        return {
            "trades_today": self.trades_today,
            "max_trades_per_day": settings.MAX_TRADES_PER_DAY,
            "daily_pnl": round(self.daily_pnl, 2),
            "daily_loss_limit": round(daily_loss_limit, 2),
            "current_drawdown": round(self._calc_drawdown(), 2),
            "max_drawdown_limit": settings.MAX_DRAWDOWN_PCT,
            "account_balance": round(self.account_balance, 2),
            "peak_balance": round(self.peak_balance, 2),
            "trading_enabled": can,
            "reason": reason if not can else None,
        }


# Singleton
risk_manager = RiskManager()
