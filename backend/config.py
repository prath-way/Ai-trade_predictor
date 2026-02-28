"""Application configuration."""
import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    APP_NAME: str = "StockPredictor AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Database - falls back to SQLite if no PostgreSQL URL
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite+aiosqlite:///./stock_predictor.db"
    )
    SYNC_DATABASE_URL: str = os.getenv(
        "SYNC_DATABASE_URL",
        "sqlite:///./stock_predictor.db"
    )

    # Trading defaults
    DEFAULT_ACCOUNT_BALANCE: float = 100000.0
    RISK_PER_TRADE_PCT: float = 1.0  # 1% risk per trade
    MAX_TRADES_PER_DAY: int = 3
    MAX_DAILY_LOSS_PCT: float = 3.0  # 3% daily loss cap
    MAX_DRAWDOWN_PCT: float = 10.0  # 10% max drawdown

    # ML defaults
    PREDICTION_THRESHOLD_CONSERVATIVE: float = 80.0
    PREDICTION_THRESHOLD_AGGRESSIVE: float = 60.0
    PREDICTION_THRESHOLD_DEFAULT: float = 70.0

    # Risk-reward
    STOP_LOSS_ATR_MULTIPLIER: float = 1.5
    RISK_REWARD_RATIO: float = 2.0

    # Transaction costs
    TRANSACTION_COST_PCT: float = 0.1  # 0.1%
    SLIPPAGE_PCT: float = 0.05  # 0.05%

    class Config:
        env_file = ".env"


settings = Settings()
