/**
 * ProbabilityGauge — animated semicircular gauge showing model confidence
 */
import { useEffect, useRef } from 'react';

export default function ProbabilityGauge({ probability = 0, direction = 'HOLD' }) {
    const canvasRef = useRef(null);

    useEffect(() => {
        const canvas = canvasRef.current;
        if (!canvas) return;

        const ctx = canvas.getContext('2d');
        const width = canvas.width;
        const height = canvas.height;
        const centerX = width / 2;
        const centerY = height - 20;
        const radius = Math.min(width, height) - 40;

        // Animation
        let currentAngle = 0;
        const targetAngle = (probability / 100) * Math.PI;

        const animate = () => {
            currentAngle += (targetAngle - currentAngle) * 0.08;

            ctx.clearRect(0, 0, width, height);

            // Background arc
            ctx.beginPath();
            ctx.arc(centerX, centerY, radius, Math.PI, 2 * Math.PI);
            ctx.strokeStyle = 'rgba(255, 255, 255, 0.06)';
            ctx.lineWidth = 16;
            ctx.lineCap = 'round';
            ctx.stroke();

            // Gradient arc
            const gradient = ctx.createLinearGradient(0, 0, width, 0);
            gradient.addColorStop(0, '#ff3366');
            gradient.addColorStop(0.4, '#ffcc00');
            gradient.addColorStop(0.7, '#00ff88');
            gradient.addColorStop(1, '#00ccff');

            ctx.beginPath();
            ctx.arc(centerX, centerY, radius, Math.PI, Math.PI + currentAngle);
            ctx.strokeStyle = gradient;
            ctx.lineWidth = 16;
            ctx.lineCap = 'round';
            ctx.stroke();

            // Glow effect
            ctx.beginPath();
            ctx.arc(centerX, centerY, radius, Math.PI, Math.PI + currentAngle);
            ctx.strokeStyle = probability > 70 ? 'rgba(0, 255, 136, 0.15)' : probability > 40 ? 'rgba(255, 204, 0, 0.15)' : 'rgba(255, 51, 102, 0.15)';
            ctx.lineWidth = 30;
            ctx.lineCap = 'round';
            ctx.stroke();

            // Percentage text
            ctx.fillStyle = '#ffffff';
            ctx.font = "bold 36px 'Inter', sans-serif";
            ctx.textAlign = 'center';
            ctx.textBaseline = 'middle';
            ctx.fillText(`${Math.round(probability)}%`, centerX, centerY - 30);

            // Direction label
            const dirColor = direction === 'UP' ? '#00ff88' : direction === 'DOWN' ? '#ff3366' : '#8892a6';
            ctx.fillStyle = dirColor;
            ctx.font = "600 14px 'Inter', sans-serif";
            ctx.fillText(direction, centerX, centerY);

            if (Math.abs(currentAngle - targetAngle) > 0.001) {
                requestAnimationFrame(animate);
            }
        };

        animate();
    }, [probability, direction]);

    const color = probability > 70 ? 'text-neon-green' : probability > 40 ? 'text-neon-yellow' : 'text-neon-red';
    const label = probability > 70 ? 'HIGH CONFIDENCE' : probability > 40 ? 'MODERATE' : 'LOW CONFIDENCE';

    return (
        <div className="glass-card p-6 flex flex-col items-center animate-fade-in">
            <h3 className="text-sm font-medium text-gray-400 mb-2 tracking-wider uppercase">Model Probability</h3>
            <canvas ref={canvasRef} width={240} height={150} />
            <div className={`mt-2 text-xs font-semibold tracking-widest ${color}`}>
                {label}
            </div>
        </div>
    );
}
