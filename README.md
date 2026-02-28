# StockPredictor AI

AI-powered stock trading assistant with ML predictions, signal generation, backtesting, and risk management.

## 🚀 Quick Start (Local Development)

### Backend
```bash
cd backend
pip install -r requirements.txt
python main.py
```
Backend runs at `http://localhost:8000`

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Frontend runs at `http://localhost:5173`

## 🐳 Docker Deployment
```bash
cp .env.example .env
docker-compose up --build
```
Access at `http://localhost`

## 🎯 Features

- **ML Prediction**: Ensemble of Logistic Regression, Random Forest, XGBoost
- **Signal Generation**: BUY/SELL/HOLD with entry, stop loss, take profit
- **Backtesting**: Vectorized with transaction costs, slippage, position sizing
- **Risk Management**: Max trades/day, daily loss cap, drawdown protection
- **Dashboard**: Dark fintech UI with TradingView charts, probability gauge, equity curve

## 📊 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health` | Health check |
| GET | `/api/data/fetch/{symbol}` | Fetch & store OHLCV data |
| POST | `/api/predict/{symbol}` | ML prediction |
| POST | `/api/train/{symbol}` | Force retrain |
| POST | `/api/signal/{symbol}` | Generate signal |
| POST | `/api/backtest/{symbol}` | Run backtest |
| GET | `/api/risk/status` | Risk status |
| WS | `/ws` | WebSocket |

## ⚠️ Disclaimer

For educational purposes only. Not financial advice. Always do your own research.
