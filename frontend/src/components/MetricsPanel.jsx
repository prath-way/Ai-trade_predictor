/**
 * MetricsPanel — performance metrics cards
 */
import { TrendingUp, TrendingDown, Target, BarChart3, AlertTriangle, DollarSign } from 'lucide-react';

const MetricCard = ({ icon: Icon, label, value, suffix = '', color = 'text-white', positive = null }) => {
    const valueColor = positive === true ? 'text-neon-green' : positive === false ? 'text-neon-red' : color;

    return (
        <div className="metric-card">
            <div className="flex items-center gap-2 mb-2">
                <Icon size={14} className="text-gray-500" />
                <span className="text-xs text-gray-500 uppercase tracking-wider">{label}</span>
            </div>
            <div className={`text-xl font-bold font-mono ${valueColor}`}>
                {typeof value === 'number' ? value.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : value}{suffix}
            </div>
        </div>
    );
};

export default function MetricsPanel({ metrics }) {
    if (!metrics) return null;

    return (
        <div className="glass-card p-5 animate-fade-in">
            <h3 className="text-sm font-medium text-gray-400 mb-4 tracking-wider uppercase">Performance Metrics</h3>
            <div className="grid grid-cols-2 lg:grid-cols-3 gap-3">
                <MetricCard
                    icon={Target}
                    label="Win Rate"
                    value={metrics.win_rate}
                    suffix="%"
                    positive={metrics.win_rate > 50}
                />
                <MetricCard
                    icon={BarChart3}
                    label="Sharpe Ratio"
                    value={metrics.sharpe_ratio}
                    positive={metrics.sharpe_ratio > 1}
                />
                <MetricCard
                    icon={AlertTriangle}
                    label="Max Drawdown"
                    value={metrics.max_drawdown}
                    suffix="%"
                    positive={metrics.max_drawdown < 10}
                />
                <MetricCard
                    icon={TrendingUp}
                    label="Profit Factor"
                    value={metrics.profit_factor}
                    positive={metrics.profit_factor > 1}
                />
                <MetricCard
                    icon={DollarSign}
                    label="Total P/L"
                    value={metrics.total_pnl}
                    suffix=""
                    positive={metrics.total_pnl > 0}
                />
                <MetricCard
                    icon={TrendingDown}
                    label="Total Trades"
                    value={metrics.total_trades}
                    color="text-neon-blue"
                />
            </div>
        </div>
    );
}
