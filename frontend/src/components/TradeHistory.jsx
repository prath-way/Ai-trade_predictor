/**
 * TradeHistory — sortable table of past trades
 */
import { ArrowUpCircle, ArrowDownCircle } from 'lucide-react';

export default function TradeHistory({ trades }) {
    if (!trades?.length) {
        return (
            <div className="glass-card p-5 animate-fade-in">
                <h3 className="text-sm font-medium text-gray-400 mb-4 tracking-wider uppercase">Trade History</h3>
                <div className="text-center text-gray-600 py-8">No trades yet. Run a backtest to see results.</div>
            </div>
        );
    }

    return (
        <div className="glass-card p-5 animate-fade-in">
            <div className="flex items-center justify-between mb-4">
                <h3 className="text-sm font-medium text-gray-400 tracking-wider uppercase">Trade History</h3>
                <span className="text-xs text-gray-500 font-mono">{trades.length} trades</span>
            </div>
            <div className="overflow-x-auto">
                <table className="w-full text-sm">
                    <thead>
                        <tr className="text-gray-500 text-xs uppercase tracking-wider border-b border-white/5">
                            <th className="text-left py-3 px-2">#</th>
                            <th className="text-left py-3 px-2">Result</th>
                            <th className="text-right py-3 px-2">Entry</th>
                            <th className="text-right py-3 px-2">Exit</th>
                            <th className="text-right py-3 px-2">SL</th>
                            <th className="text-right py-3 px-2">TP</th>
                            <th className="text-right py-3 px-2">Size</th>
                            <th className="text-right py-3 px-2">P/L</th>
                            <th className="text-right py-3 px-2">Date</th>
                        </tr>
                    </thead>
                    <tbody>
                        {trades.slice(0, 50).map((trade, i) => (
                            <tr key={i} className="border-b border-white/[0.02] hover:bg-white/[0.02] transition-colors">
                                <td className="py-2.5 px-2 text-gray-500 font-mono text-xs">{i + 1}</td>
                                <td className="py-2.5 px-2">
                                    {trade.result === 'win' ? (
                                        <div className="flex items-center gap-1">
                                            <ArrowUpCircle size={14} className="text-neon-green" />
                                            <span className="neon-badge-green text-[10px]">WIN</span>
                                        </div>
                                    ) : (
                                        <div className="flex items-center gap-1">
                                            <ArrowDownCircle size={14} className="text-neon-red" />
                                            <span className="neon-badge-red text-[10px]">LOSS</span>
                                        </div>
                                    )}
                                </td>
                                <td className="py-2.5 px-2 text-right font-mono text-xs">${trade.entry_price?.toFixed(2)}</td>
                                <td className="py-2.5 px-2 text-right font-mono text-xs">${trade.exit_price?.toFixed(2)}</td>
                                <td className="py-2.5 px-2 text-right font-mono text-xs text-neon-red/60">${trade.stop_loss?.toFixed(2)}</td>
                                <td className="py-2.5 px-2 text-right font-mono text-xs text-neon-green/60">${trade.take_profit?.toFixed(2)}</td>
                                <td className="py-2.5 px-2 text-right font-mono text-xs">{trade.position_size}</td>
                                <td className={`py-2.5 px-2 text-right font-mono text-xs font-bold ${trade.pnl >= 0 ? 'text-neon-green' : 'text-neon-red'}`}>
                                    {trade.pnl >= 0 ? '+' : ''}{trade.pnl?.toFixed(2)}
                                </td>
                                <td className="py-2.5 px-2 text-right text-gray-500 text-xs">
                                    {trade.entry_time ? new Date(trade.entry_time).toLocaleDateString() : '-'}
                                </td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
