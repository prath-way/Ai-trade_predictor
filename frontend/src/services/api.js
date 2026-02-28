/**
 * API service — centralized HTTP client for backend.
 */
import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
    baseURL: API_BASE,
    timeout: 60000,  // 60s timeout for ML training
    headers: { 'Content-Type': 'application/json' },
});

// ─── Data ──────────────────────────────────────────────

export const fetchStockData = (symbol, period = '6mo', interval = '1d') =>
    api.get(`/data/fetch/${symbol}`, { params: { period, interval } });

export const loadStockData = (symbol, interval = '1d') =>
    api.get(`/data/load/${symbol}`, { params: { interval } });

export const getAssets = () =>
    api.get('/data/assets');

// ─── Prediction ────────────────────────────────────────

export const predictStock = (symbol, period = '1y', interval = '1d') =>
    api.post(`/predict/${symbol}`, null, { params: { period, interval } });

export const trainModel = (symbol, period = '2y', interval = '1d') =>
    api.post(`/train/${symbol}`, null, { params: { period, interval } });

export const getModelMetrics = () =>
    api.get('/model/metrics');

// ─── Signal ────────────────────────────────────────────

export const getSignal = (symbol, mode = 'default', balance = null) =>
    api.post(`/signal/${symbol}`, null, { params: { mode, ...(balance && { balance }) } });

export const getRiskStatus = () =>
    api.get('/risk/status');

// ─── Backtest ──────────────────────────────────────────

export const runBacktest = (symbol, period = '1y', interval = '1d', initialBalance = 100000, mode = 'default') =>
    api.post(`/backtest/${symbol}`, null, { params: { period, interval, initial_balance: initialBalance, mode } });

// ─── Health ────────────────────────────────────────────

export const healthCheck = () => api.get('/health');

export default api;
