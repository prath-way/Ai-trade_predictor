/**
 * Dashboard — Main page with forex/commodities support and advanced signals
 */
import { useState, useEffect, useCallback } from 'react';
import StockChart from '../components/StockChart';
import ProbabilityGauge from '../components/ProbabilityGauge';
import MetricsPanel from '../components/MetricsPanel';
import EquityCurve from '../components/EquityCurve';
import TradeHistory from '../components/TradeHistory';
import SignalPanel from '../components/SignalPanel';
import ModeToggle from '../components/ModeToggle';
import { fetchStockData, loadStockData, predictStock, getSignal, runBacktest, getRiskStatus } from '../services/api';
import { useWebSocket } from '../hooks/useWebSocket';
import { Search, RefreshCcw, Activity, Zap, Shield, TrendingUp, Globe, Gem, BarChart3 } from 'lucide-react';

// Asset categories
const ASSET_TABS = [
    { key: 'stocks', label: 'Stocks', icon: BarChart3, symbols: ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META'] },
    { key: 'forex', label: 'Forex', icon: Globe, symbols: ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDINR'] },
    { key: 'commodities', label: 'Commodities', icon: Gem, symbols: ['GOLD', 'SILVER', 'CRUDE', 'NGAS', 'COPPER'] },
    { key: 'crypto', label: 'Crypto', icon: Zap, symbols: ['BTC', 'ETH'] },
    { key: 'indices', label: 'Indices', icon: TrendingUp, symbols: ['SPY', 'QQQ', 'NIFTY', 'SENSEX'] },
];

export default function Dashboard() {
    const [symbol, setSymbol] = useState('AAPL');
    const [inputSymbol, setInputSymbol] = useState('AAPL');
    const [mode, setMode] = useState('default');
    const [activeTab, setActiveTab] = useState('stocks');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    // Data states
    const [stockData, setStockData] = useState([]);
    const [prediction, setPrediction] = useState(null);
    const [signal, setSignal] = useState(null);
    const [backtestResult, setBacktestResult] = useState(null);
    const [riskStatus, setRiskStatus] = useState(null);

    // WebSocket
    const { isConnected } = useWebSocket();

    const loadAllData = useCallback(async (sym, tradeMode) => {
        setLoading(true);
        setError(null);

        try {
            // Fetch stock data from yfinance
            await fetchStockData(sym, '1y', '1d');
            // Load stored OHLCV data for the chart
            const loadRes = await loadStockData(sym, '1d');
            setStockData(loadRes.data.data || []);

            // Get prediction
            try {
                const predRes = await predictStock(sym, '1y', '1d');
                setPrediction(predRes.data);
            } catch (e) {
                console.warn('Prediction failed:', e.message);
            }

            // Get signal
            try {
                const sigRes = await getSignal(sym, tradeMode);
                setSignal(sigRes.data);
            } catch (e) {
                console.warn('Signal failed:', e.message);
            }

            // Run backtest
            try {
                const btRes = await runBacktest(sym, '1y', '1d', 100000, tradeMode);
                setBacktestResult(btRes.data);
            } catch (e) {
                console.warn('Backtest failed:', e.message);
            }

            // Risk status
            try {
                const riskRes = await getRiskStatus();
                setRiskStatus(riskRes.data);
            } catch (e) {
                console.warn('Risk status failed:', e.message);
            }

        } catch (e) {
            setError(e.response?.data?.detail || e.message || 'Failed to load data');
        } finally {
            setLoading(false);
        }
    }, []);

    useEffect(() => {
        loadAllData(symbol, mode);
    }, [symbol, mode, loadAllData]);

    const handleSearch = (e) => {
        e.preventDefault();
        const sym = inputSymbol.trim().toUpperCase();
        if (sym) {
            setSymbol(sym);
        }
    };

    const handleRefresh = () => {
        loadAllData(symbol, mode);
    };

    const currentTab = ASSET_TABS.find(t => t.key === activeTab);

    return (
        <div className="min-h-screen bg-dark-900">
            {/* Header */}
            <header className="sticky top-0 z-50 backdrop-blur-xl bg-dark-900/80 border-b border-white/5">
                <div className="max-w-[1600px] mx-auto px-4 py-3 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-neon-green via-neon-blue to-neon-purple flex items-center justify-center shadow-neon-green">
                            <Zap size={20} className="text-dark-900" />
                        </div>
                        <div>
                            <h1 className="text-lg font-bold gradient-text">StockPredictor AI</h1>
                            <p className="text-[10px] text-gray-500 -mt-0.5">Multi-Asset ML Trading Assistant</p>
                        </div>
                    </div>

                    {/* Search */}
                    <form onSubmit={handleSearch} className="flex items-center gap-2">
                        <div className="relative">
                            <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
                            <input
                                type="text"
                                value={inputSymbol}
                                onChange={(e) => setInputSymbol(e.target.value.toUpperCase())}
                                placeholder="Symbol..."
                                className="bg-white/5 border border-white/10 rounded-xl pl-9 pr-4 py-2 text-sm text-white placeholder-gray-600 focus:outline-none focus:border-neon-green/30 transition-colors w-32 font-mono"
                            />
                        </div>
                        <button type="submit" className="btn-glow text-sm py-2 px-4">
                            Analyze
                        </button>
                        <button
                            type="button"
                            onClick={handleRefresh}
                            className="p-2 rounded-xl border border-white/10 hover:border-white/20 text-gray-400 hover:text-white transition-all"
                        >
                            <RefreshCcw size={16} className={loading ? 'animate-spin' : ''} />
                        </button>
                    </form>

                    {/* Status */}
                    <div className="flex items-center gap-4">
                        <div className="flex items-center gap-2 text-xs">
                            <div className={`pulse-dot ${isConnected ? 'bg-neon-green' : 'bg-neon-red'}`}></div>
                            <span className="text-gray-500">{isConnected ? 'Live' : 'Offline'}</span>
                        </div>
                        {signal?.asset_type && (
                            <span className="neon-badge-blue text-[10px] uppercase">{signal.asset_type}</span>
                        )}
                        {riskStatus && (
                            <div className={`flex items-center gap-1 text-xs ${riskStatus.trading_enabled ? 'text-neon-green' : 'text-neon-red'}`}>
                                <Shield size={12} />
                                <span className="font-mono">{riskStatus.trades_today}/{riskStatus.max_trades_per_day}</span>
                            </div>
                        )}
                    </div>
                </div>

                {/* Asset Category Tabs */}
                <div className="max-w-[1600px] mx-auto px-4 pb-1 flex gap-1 border-b border-white/5">
                    {ASSET_TABS.map(tab => {
                        const Icon = tab.icon;
                        return (
                            <button
                                key={tab.key}
                                onClick={() => setActiveTab(tab.key)}
                                className={`flex items-center gap-1.5 px-4 py-2 rounded-t-lg text-xs font-medium transition-all ${activeTab === tab.key
                                        ? 'bg-white/5 text-neon-green border-b-2 border-neon-green'
                                        : 'text-gray-500 hover:text-gray-300'
                                    }`}
                            >
                                <Icon size={12} />
                                {tab.label}
                            </button>
                        );
                    })}
                </div>

                {/* Quick Symbols for active tab */}
                <div className="max-w-[1600px] mx-auto px-4 py-2 flex gap-1.5 overflow-x-auto">
                    {currentTab?.symbols.map(sym => (
                        <button
                            key={sym}
                            onClick={() => { setInputSymbol(sym); setSymbol(sym); }}
                            className={`px-3 py-1 rounded-lg text-xs font-mono transition-all ${symbol === sym
                                    ? 'bg-neon-green/10 text-neon-green border border-neon-green/20'
                                    : 'text-gray-500 hover:text-gray-300 border border-transparent hover:border-white/10'
                                }`}
                        >
                            {sym}
                        </button>
                    ))}
                </div>
            </header>

            {/* Error Banner */}
            {error && (
                <div className="max-w-[1600px] mx-auto px-4 mt-2">
                    <div className="p-3 rounded-xl bg-neon-red/10 border border-neon-red/20 text-neon-red text-sm flex items-center gap-2 animate-slide-up">
                        <Activity size={16} />
                        {error}
                    </div>
                </div>
            )}

            {/* Loading */}
            {loading && (
                <div className="max-w-[1600px] mx-auto px-4 mt-2">
                    <div className="p-3 rounded-xl bg-neon-blue/10 border border-neon-blue/20 text-neon-blue text-sm flex items-center gap-2 animate-slide-up">
                        <RefreshCcw size={16} className="animate-spin" />
                        Analyzing {symbol}... Training ML models, computing 35+ features, generating confluence signal...
                    </div>
                </div>
            )}

            {/* Main Grid */}
            <main className="max-w-[1600px] mx-auto px-4 py-4">
                <div className="grid grid-cols-12 gap-4">
                    {/* Chart — Full Width */}
                    <div className="col-span-12">
                        <StockChart data={stockData} signal={signal} symbol={signal?.asset_name || symbol} />
                    </div>

                    {/* Left Column — Signal & Gauge */}
                    <div className="col-span-12 lg:col-span-3 flex flex-col gap-4">
                        <ModeToggle mode={mode} onModeChange={setMode} />
                        <ProbabilityGauge
                            probability={prediction?.probability || 0}
                            direction={prediction?.direction || 'HOLD'}
                        />
                        <SignalPanel signal={signal} riskStatus={riskStatus} />

                        {/* Confluence Factors */}
                        {signal?.confluence_factors && (
                            <div className="glass-card p-4 animate-fade-in">
                                <div className="flex items-center justify-between mb-3">
                                    <h3 className="text-sm font-medium text-gray-400 tracking-wider uppercase">Confluence Score</h3>
                                    <span className={`text-lg font-bold font-mono ${(signal.confluence_score || 0) >= 60 ? 'text-neon-green' : (signal.confluence_score || 0) >= 40 ? 'text-neon-yellow' : 'text-neon-red'
                                        }`}>
                                        {signal.confluence_score?.toFixed(0)}%
                                    </span>
                                </div>
                                {/* Confluence bar */}
                                <div className="w-full h-2 rounded-full bg-white/5 mb-3 overflow-hidden">
                                    <div
                                        className={`h-full rounded-full transition-all duration-1000 ${(signal.confluence_score || 0) >= 60 ? 'bg-neon-green' : (signal.confluence_score || 0) >= 40 ? 'bg-neon-yellow' : 'bg-neon-red'
                                            }`}
                                        style={{ width: `${Math.min(signal.confluence_score || 0, 100)}%` }}
                                    />
                                </div>
                                <div className="space-y-1.5 text-xs">
                                    {Object.entries(signal.confluence_factors).map(([key, value]) => (
                                        <div key={key} className="flex justify-between items-center">
                                            <span className="text-gray-500 capitalize">{key.replace('_', ' ')}</span>
                                            <span className={`font-mono ${value?.startsWith?.('✅') ? 'text-neon-green' :
                                                    value?.startsWith?.('🔴') ? 'text-neon-red' : 'text-gray-400'
                                                }`}>
                                                {value?.replace?.('✅ ', '')?.replace?.('❌ ', '')?.replace?.('🔴 ', '')?.replace?.('➖ ', '') || value}
                                            </span>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        {/* Sentiment */}
                        {signal?.sentiment_details && (
                            <div className="glass-card p-4 animate-fade-in">
                                <h3 className="text-sm font-medium text-gray-400 mb-2 tracking-wider uppercase">News Sentiment</h3>
                                <div className="flex items-center justify-between">
                                    <span className={`text-lg font-bold capitalize ${signal.sentiment_details.label === 'bullish' ? 'text-neon-green' :
                                            signal.sentiment_details.label === 'bearish' ? 'text-neon-red' : 'text-gray-400'
                                        }`}>
                                        {signal.sentiment_details.label}
                                    </span>
                                    <span className="text-xs text-gray-500 font-mono">
                                        Score: {signal.sentiment_details.score?.toFixed(2)}
                                    </span>
                                </div>
                                {signal.sentiment_details.articles_analyzed > 0 && (
                                    <p className="text-[10px] text-gray-600 mt-1">
                                        Based on {signal.sentiment_details.articles_analyzed} articles
                                    </p>
                                )}
                            </div>
                        )}
                    </div>

                    {/* Right Column — Metrics & Charts */}
                    <div className="col-span-12 lg:col-span-9 flex flex-col gap-4">
                        {/* Model Info Bar */}
                        {prediction?.model_scores && (
                            <div className="glass-card p-4 animate-fade-in">
                                <div className="flex items-center justify-between mb-3">
                                    <h3 className="text-sm font-medium text-gray-400 tracking-wider uppercase">Model Ensemble</h3>
                                    <div className="flex items-center gap-2">
                                        <span className="text-xs text-gray-500">Agreement:</span>
                                        <span className={`text-sm font-mono font-bold ${(prediction.model_agreement || 0) > 70 ? 'text-neon-green' : 'text-neon-yellow'
                                            }`}>
                                            {prediction.model_agreement?.toFixed(0)}%
                                        </span>
                                        {prediction.walk_forward_reliable === false && (
                                            <span className="neon-badge-red text-[10px]">⚠️ LOW RELIABILITY</span>
                                        )}
                                    </div>
                                </div>
                                <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
                                    {Object.entries(prediction.model_scores).map(([name, score]) => (
                                        <div key={name} className="metric-card text-center py-2">
                                            <div className="text-[10px] text-gray-500 uppercase mb-1">
                                                {name.replace('_', ' ').replace('gradient boosting', 'GBM')}
                                            </div>
                                            <div className={`text-sm font-mono font-bold ${score > 55 ? 'text-neon-green' : score < 45 ? 'text-neon-red' : 'text-white'}`}>
                                                {typeof score === 'number' ? `${score.toFixed(1)}%` : '-'}
                                            </div>
                                        </div>
                                    ))}
                                </div>
                            </div>
                        )}

                        <MetricsPanel metrics={backtestResult?.metrics} />
                        <EquityCurve
                            equityCurve={backtestResult?.equity_curve}
                            initialBalance={100000}
                        />
                        <TradeHistory trades={backtestResult?.trades} />
                    </div>
                </div>
            </main>

            {/* Footer */}
            <footer className="max-w-[1600px] mx-auto px-4 py-6 border-t border-white/5 mt-4">
                <div className="flex items-center justify-between text-xs text-gray-600">
                    <span>StockPredictor AI v2.0 — Multi-Asset ML Trading Assistant (LSTM + XGBoost + RF + GBM)</span>
                    <span>⚠️ For educational purposes only. Not financial advice.</span>
                </div>
            </footer>
        </div>
    );
}
