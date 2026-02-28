/**
 * EquityCurve — Chart.js area chart of equity over time
 */
import { Line } from 'react-chartjs-2';
import {
    Chart as ChartJS,
    CategoryScale,
    LinearScale,
    PointElement,
    LineElement,
    Title,
    Tooltip,
    Filler,
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Filler);

export default function EquityCurve({ equityCurve, initialBalance = 100000 }) {
    if (!equityCurve?.length) return null;

    const labels = equityCurve.map((p, i) => {
        if (p.timestamp) {
            const date = new Date(p.timestamp);
            return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        }
        return `#${i}`;
    });

    const values = equityCurve.map(p => p.balance);
    const isProfit = values[values.length - 1] >= initialBalance;

    const data = {
        labels,
        datasets: [
            {
                label: 'Equity',
                data: values,
                borderColor: isProfit ? '#00ff88' : '#ff3366',
                backgroundColor: isProfit
                    ? 'rgba(0, 255, 136, 0.05)'
                    : 'rgba(255, 51, 102, 0.05)',
                borderWidth: 2,
                fill: true,
                tension: 0.4,
                pointRadius: 0,
                pointHoverRadius: 4,
                pointHoverBackgroundColor: isProfit ? '#00ff88' : '#ff3366',
            },
            {
                label: 'Initial Balance',
                data: Array(labels.length).fill(initialBalance),
                borderColor: 'rgba(255, 255, 255, 0.1)',
                borderWidth: 1,
                borderDash: [5, 5],
                pointRadius: 0,
                fill: false,
            },
        ],
    };

    const options = {
        responsive: true,
        maintainAspectRatio: false,
        interaction: {
            mode: 'index',
            intersect: false,
        },
        plugins: {
            legend: { display: false },
            tooltip: {
                backgroundColor: 'rgba(15, 21, 32, 0.95)',
                borderColor: 'rgba(255, 255, 255, 0.1)',
                borderWidth: 1,
                titleFont: { family: "'Inter', sans-serif" },
                bodyFont: { family: "'JetBrains Mono', monospace" },
                padding: 12,
                callbacks: {
                    label: (ctx) => `$${ctx.parsed.y.toLocaleString(undefined, { minimumFractionDigits: 2 })}`,
                },
            },
        },
        scales: {
            x: {
                display: true,
                ticks: {
                    color: '#4a5568',
                    maxTicksLimit: 8,
                    font: { size: 10 },
                },
                grid: { color: 'rgba(255, 255, 255, 0.02)' },
            },
            y: {
                display: true,
                ticks: {
                    color: '#4a5568',
                    font: { size: 10, family: "'JetBrains Mono', monospace" },
                    callback: (v) => `$${(v / 1000).toFixed(0)}k`,
                },
                grid: { color: 'rgba(255, 255, 255, 0.02)' },
            },
        },
    };

    const pnl = values[values.length - 1] - initialBalance;
    const pnlPct = ((pnl / initialBalance) * 100).toFixed(2);

    return (
        <div className="glass-card p-5 animate-fade-in">
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-400 tracking-wider uppercase">Equity Curve</h3>
                <div className={`text-sm font-mono font-bold ${isProfit ? 'text-neon-green' : 'text-neon-red'}`}>
                    {isProfit ? '+' : ''}{pnlPct}%
                </div>
            </div>
            <div className="h-[250px]">
                <Line data={data} options={options} />
            </div>
        </div>
    );
}
