/**
 * SignalPanel — live BUY/SELL/HOLD signal display with confluence info
 */
import { Crosshair, ShieldCheck, TrendingUp, AlertOctagon, Gauge } from 'lucide-react';

export default function SignalPanel({ signal, riskStatus }) {
    if (!signal) {
        return (
            <div className="glass-card p-5 animate-fade-in">
                <h3 className="text-sm font-medium text-gray-400 mb-4 tracking-wider uppercase">Signal</h3>
                <div className="text-center text-gray-600 py-4">Select an asset to generate signals</div>
            </div>
        );
    }

    const isBuy = signal.signal === 'BUY';
    const isSell = signal.signal === 'SELL';

    const signalColor = isBuy ? 'text-neon-green' : isSell ? 'text-neon-red' : 'text-gray-400';
    const signalBg = isBuy ? 'bg-neon-green/10 border-neon-green/30' : isSell ? 'bg-neon-red/10 border-neon-red/30' : 'bg-white/5 border-white/10';
    const signalGlow = isBuy ? 'animate-pulse-green' : isSell ? 'animate-pulse-red' : '';

    return (
        <div className="glass-card p-5 animate-fade-in">
            <h3 className="text-sm font-medium text-gray-400 mb-4 tracking-wider uppercase">Trading Signal</h3>

            {/* Signal Badge */}
            <div className={`text-center py-4 rounded-xl border ${signalBg} ${signalGlow} mb-4`}>
                <div className={`text-3xl font-black ${signalColor} tracking-wider`}>
                    {signal.signal}
                </div>
                <div className="text-xs text-gray-500 mt-1 flex items-center justify-center gap-2">
                    <span>{signal.mode?.toUpperCase()} MODE</span>
                    {signal.volatility_regime && (
                        <span className="neon-badge-blue text-[9px]">{signal.volatility_regime.toUpperCase()} VOL</span>
                    )}
                </div>
            </div>

            {/* Signal Details */}
            <div className="grid grid-cols-2 gap-3 text-sm">
                <div className="flex flex-col gap-1">
                    <span className="text-gray-500 text-xs flex items-center gap-1">
                        <Crosshair size={12} /> Entry Price
                    </span>
                    <span className="font-mono font-bold text-neon-blue">${signal.entry_price?.toFixed(2)}</span>
                </div>
                <div className="flex flex-col gap-1">
                    <span className="text-gray-500 text-xs flex items-center gap-1">
                        <AlertOctagon size={12} /> Stop Loss
                    </span>
                    <span className="font-mono font-bold text-neon-red">${signal.stop_loss?.toFixed(2)}</span>
                </div>
                <div className="flex flex-col gap-1">
                    <span className="text-gray-500 text-xs flex items-center gap-1">
                        <TrendingUp size={12} /> Take Profit
                    </span>
                    <span className="font-mono font-bold text-neon-green">${signal.take_profit?.toFixed(2)}</span>
                </div>
                <div className="flex flex-col gap-1">
                    <span className="text-gray-500 text-xs flex items-center gap-1">
                        <ShieldCheck size={12} /> Position Size
                    </span>
                    <span className="font-mono font-bold text-white">{signal.position_size} units</span>
                </div>
            </div>

            {/* Indicators */}
            <div className="mt-4 pt-4 border-t border-white/5 grid grid-cols-2 gap-2 text-xs">
                <div className="flex justify-between">
                    <span className="text-gray-500">RSI</span>
                    <span className={`font-mono ${signal.rsi < 30 ? 'text-neon-green' : signal.rsi > 70 ? 'text-neon-red' : 'text-white'}`}>
                        {signal.rsi?.toFixed(1)}
                    </span>
                </div>
                <div className="flex justify-between">
                    <span className="text-gray-500">ADX</span>
                    <span className={`font-mono ${signal.adx > 25 ? 'text-neon-green' : 'text-gray-400'}`}>
                        {signal.adx?.toFixed(1)}
                    </span>
                </div>
                <div className="flex justify-between">
                    <span className="text-gray-500">Risk Amount</span>
                    <span className="font-mono text-neon-yellow">${signal.risk_amount?.toFixed(0)}</span>
                </div>
                <div className="flex justify-between">
                    <span className="text-gray-500">Probability</span>
                    <span className="font-mono text-neon-blue">{signal.probability?.toFixed(1)}%</span>
                </div>
                <div className="flex justify-between">
                    <span className="text-gray-500">Agreement</span>
                    <span className={`font-mono ${signal.model_agreement > 70 ? 'text-neon-green' : 'text-white'}`}>
                        {signal.model_agreement?.toFixed(0)}%
                    </span>
                </div>
                <div className="flex justify-between">
                    <span className="text-gray-500">ATR</span>
                    <span className="font-mono text-white">{signal.atr?.toFixed(4)}</span>
                </div>
            </div>

            {/* Risk Override Warning */}
            {signal.risk_override && (
                <div className="mt-3 p-2 rounded-lg bg-neon-red/10 border border-neon-red/20 text-xs text-neon-red flex items-center gap-2">
                    <AlertOctagon size={14} />
                    <span>Trading disabled by risk manager: {signal.risk_check?.reason}</span>
                </div>
            )}
        </div>
    );
}
