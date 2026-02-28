/**
 * StockChart — TradingView Lightweight Charts integration
 * Shows candlestick chart with entry/SL/TP markers
 */
import { useEffect, useRef, useState } from 'react';
import { createChart } from 'lightweight-charts';

export default function StockChart({ data, signal, symbol }) {
    const chartContainerRef = useRef(null);
    const chartRef = useRef(null);
    const seriesRef = useRef(null);

    useEffect(() => {
        if (!chartContainerRef.current || !data?.length) return;

        // Clean up previous chart
        if (chartRef.current) {
            chartRef.current.remove();
        }

        const chart = createChart(chartContainerRef.current, {
            layout: {
                background: { color: 'transparent' },
                textColor: '#8892a6',
                fontFamily: "'Inter', sans-serif",
            },
            grid: {
                vertLines: { color: 'rgba(255, 255, 255, 0.03)' },
                horzLines: { color: 'rgba(255, 255, 255, 0.03)' },
            },
            crosshair: {
                mode: 0,
                vertLine: { color: 'rgba(0, 204, 255, 0.3)', width: 1, style: 2 },
                horzLine: { color: 'rgba(0, 204, 255, 0.3)', width: 1, style: 2 },
            },
            rightPriceScale: {
                borderColor: 'rgba(255, 255, 255, 0.06)',
            },
            timeScale: {
                borderColor: 'rgba(255, 255, 255, 0.06)',
                timeVisible: true,
            },
            width: chartContainerRef.current.clientWidth,
            height: 400,
        });

        // Candlestick series
        const candleSeries = chart.addCandlestickSeries({
            upColor: '#00ff88',
            downColor: '#ff3366',
            borderUpColor: '#00ff88',
            borderDownColor: '#ff3366',
            wickUpColor: '#00ff88',
            wickDownColor: '#ff3366',
        });

        // Format data for Lightweight Charts
        const chartData = data.map(d => ({
            time: typeof d.timestamp === 'string' ? d.timestamp.split('T')[0] : d.timestamp,
            open: d.open,
            high: d.high,
            low: d.low,
            close: d.close,
        }));

        candleSeries.setData(chartData);

        // Add volume histogram
        const volumeSeries = chart.addHistogramSeries({
            color: 'rgba(0, 204, 255, 0.15)',
            priceFormat: { type: 'volume' },
            priceScaleId: 'volume',
        });

        chart.priceScale('volume').applyOptions({
            scaleMargins: { top: 0.85, bottom: 0 },
        });

        volumeSeries.setData(
            data.map(d => ({
                time: typeof d.timestamp === 'string' ? d.timestamp.split('T')[0] : d.timestamp,
                value: d.volume,
                color: d.close >= d.open ? 'rgba(0, 255, 136, 0.15)' : 'rgba(255, 51, 102, 0.15)',
            }))
        );

        // Add signal markers
        if (signal && signal.signal !== 'HOLD') {
            const markers = [];
            const lastTime = chartData[chartData.length - 1]?.time;
            if (lastTime) {
                markers.push({
                    time: lastTime,
                    position: signal.signal === 'BUY' ? 'belowBar' : 'aboveBar',
                    color: signal.signal === 'BUY' ? '#00ff88' : '#ff3366',
                    shape: signal.signal === 'BUY' ? 'arrowUp' : 'arrowDown',
                    text: `${signal.signal} @ ${signal.entry_price}`,
                });
            }
            candleSeries.setMarkers(markers);

            // Add price lines for SL and TP
            if (signal.stop_loss) {
                candleSeries.createPriceLine({
                    price: signal.stop_loss,
                    color: '#ff3366',
                    lineWidth: 1,
                    lineStyle: 2,
                    axisLabelVisible: true,
                    title: 'Stop Loss',
                });
            }
            if (signal.take_profit) {
                candleSeries.createPriceLine({
                    price: signal.take_profit,
                    color: '#00ff88',
                    lineWidth: 1,
                    lineStyle: 2,
                    axisLabelVisible: true,
                    title: 'Take Profit',
                });
            }
            if (signal.entry_price) {
                candleSeries.createPriceLine({
                    price: signal.entry_price,
                    color: '#00ccff',
                    lineWidth: 1,
                    lineStyle: 2,
                    axisLabelVisible: true,
                    title: 'Entry',
                });
            }
        }

        chart.timeScale().fitContent();
        chartRef.current = chart;
        seriesRef.current = candleSeries;

        // Resize handler
        const handleResize = () => {
            if (chartContainerRef.current && chartRef.current) {
                chartRef.current.applyOptions({
                    width: chartContainerRef.current.clientWidth,
                });
            }
        };
        window.addEventListener('resize', handleResize);

        return () => {
            window.removeEventListener('resize', handleResize);
            if (chartRef.current) {
                chartRef.current.remove();
                chartRef.current = null;
            }
        };
    }, [data, signal]);

    return (
        <div className="glass-card p-4 animate-fade-in">
            <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                    <h2 className="text-lg font-semibold text-white">{symbol || 'Stock'} Chart</h2>
                    <div className="pulse-dot bg-neon-green"></div>
                </div>
                <div className="flex items-center gap-2 text-xs text-gray-500">
                    <span className="flex items-center gap-1">
                        <span className="w-3 h-0.5 bg-neon-green inline-block rounded"></span> Entry
                    </span>
                    <span className="flex items-center gap-1">
                        <span className="w-3 h-0.5 bg-neon-red inline-block rounded"></span> Stop Loss
                    </span>
                    <span className="flex items-center gap-1">
                        <span className="w-3 h-0.5 bg-neon-blue inline-block rounded"></span> Take Profit
                    </span>
                </div>
            </div>
            <div ref={chartContainerRef} className="w-full" />
        </div>
    );
}
