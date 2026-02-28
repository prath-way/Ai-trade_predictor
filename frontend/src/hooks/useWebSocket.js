/**
 * Custom WebSocket hook for real-time updates.
 */
import { useState, useEffect, useCallback, useRef } from 'react';

export function useWebSocket(url = null) {
    const [isConnected, setIsConnected] = useState(false);
    const [lastMessage, setLastMessage] = useState(null);
    const wsRef = useRef(null);
    const reconnectTimeout = useRef(null);

    const wsUrl = url || `ws://${window.location.hostname}:8000/ws`;

    const connect = useCallback(() => {
        try {
            const ws = new WebSocket(wsUrl);

            ws.onopen = () => {
                setIsConnected(true);
                console.log('🔌 WebSocket connected');
            };

            ws.onmessage = (event) => {
                try {
                    const data = JSON.parse(event.data);
                    setLastMessage(data);
                } catch {
                    setLastMessage(event.data);
                }
            };

            ws.onclose = () => {
                setIsConnected(false);
                console.log('🔌 WebSocket disconnected, reconnecting...');
                reconnectTimeout.current = setTimeout(connect, 3000);
            };

            ws.onerror = () => {
                setIsConnected(false);
            };

            wsRef.current = ws;
        } catch {
            setIsConnected(false);
        }
    }, [wsUrl]);

    const sendMessage = useCallback((data) => {
        if (wsRef.current?.readyState === WebSocket.OPEN) {
            wsRef.current.send(JSON.stringify(data));
        }
    }, []);

    useEffect(() => {
        connect();
        return () => {
            if (reconnectTimeout.current) clearTimeout(reconnectTimeout.current);
            if (wsRef.current) wsRef.current.close();
        };
    }, [connect]);

    return { isConnected, lastMessage, sendMessage };
}
