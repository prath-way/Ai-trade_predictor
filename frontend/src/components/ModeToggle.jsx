/**
 * ModeToggle — switch between Aggressive / Default / Conservative modes
 */

export default function ModeToggle({ mode, onModeChange }) {
    const modes = [
        { key: 'aggressive', label: 'Aggressive', color: 'text-neon-red', desc: '60%+ threshold' },
        { key: 'default', label: 'Standard', color: 'text-neon-blue', desc: '70%+ threshold' },
        { key: 'conservative', label: 'Conservative', color: 'text-neon-green', desc: '80%+ threshold' },
    ];

    return (
        <div className="glass-card p-4 animate-fade-in">
            <h3 className="text-sm font-medium text-gray-400 mb-3 tracking-wider uppercase">Trading Mode</h3>
            <div className="flex gap-2">
                {modes.map(m => {
                    const isActive = mode === m.key;
                    return (
                        <button
                            key={m.key}
                            onClick={() => onModeChange(m.key)}
                            className={`flex-1 py-3 px-3 rounded-xl text-center transition-all duration-300 border ${isActive
                                    ? `bg-white/10 border-white/20 ${m.color} shadow-lg`
                                    : 'bg-transparent border-white/5 text-gray-500 hover:border-white/10 hover:text-gray-300'
                                }`}
                        >
                            <div className={`text-sm font-semibold ${isActive ? m.color : ''}`}>
                                {m.label}
                            </div>
                            <div className="text-[10px] text-gray-500 mt-0.5">{m.desc}</div>
                        </button>
                    );
                })}
            </div>
        </div>
    );
}
