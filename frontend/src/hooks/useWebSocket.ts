import { useEffect, useCallback, useRef } from 'react';
import { useChatStore } from '../store/chatStore';
import { WebSocketMessage } from '../types/api';

const WS_URL = 'ws://localhost:8000/api/v1/chat/stream';

export const useWebSocket = () => {
  const {
    ws
  } = useChatStore();
  
  const reconnectTimeoutRef = useRef<NodeJS.Timeout>();
  const reconnectAttemptsRef = useRef(0);
  const maxReconnectAttempts = 5;
  
  const handleMessage = useCallback((message: WebSocketMessage) => {
    const { setCurrentSession, loadSessionHistory, setAgentThinking, addAgentStep, addMessage } = useChatStore.getState();
    
    switch (message.type) {
      case 'session_status':
        if (message.data.status === 'created') {
          setCurrentSession({
            session_id: message.data.session_id,
            status: 'active',
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString(),
            message_count: 0,
            agent_config: message.data.agent_config
          });
        }
        break;
        
      case 'session_history':
        loadSessionHistory(message.data.messages);
        break;
        
      case 'agent_thinking':
        setAgentThinking(true, message.data);
        break;
        
      case 'agent_step':
        addAgentStep(message.data);
        break;
        
      case 'final_answer':
        setAgentThinking(false);
        addMessage({
          role: 'assistant',
          content: message.data,
          timestamp: message.timestamp
        });
        break;
        
      case 'error':
        setAgentThinking(false);
        console.error('Agent error:', message.data);
        addMessage({
          role: 'assistant',
          content: `Error: ${message.data.error}`,
          timestamp: message.timestamp,
          metadata: { error: true }
        });
        break;
        
      default:
        console.log('Unknown message type:', message.type);
    }
  }, []);

  const connect = useCallback(() => {
    try {
      const { setConnectionStatus, setWebSocket, setAgentThinking } = useChatStore.getState();
      const websocket = new WebSocket(WS_URL);
      
      websocket.onopen = () => {
        console.log('WebSocket connected');
        setConnectionStatus(true);
        setWebSocket(websocket);
        reconnectAttemptsRef.current = 0;
      };
      
      websocket.onmessage = (event) => {
        try {
          const message: WebSocketMessage = JSON.parse(event.data);
          handleMessage(message);
        } catch (error) {
          console.error('Error parsing WebSocket message:', error);
        }
      };
      
      websocket.onclose = () => {
        console.log('WebSocket disconnected');
        const { setConnectionStatus, setWebSocket, setAgentThinking } = useChatStore.getState();
        setConnectionStatus(false);
        setWebSocket(null);
        setAgentThinking(false);
        
        // Attempt to reconnect
        if (reconnectAttemptsRef.current < maxReconnectAttempts) {
          reconnectAttemptsRef.current++;
          reconnectTimeoutRef.current = setTimeout(() => {
            console.log(`Attempting to reconnect... (${reconnectAttemptsRef.current}/${maxReconnectAttempts})`);
            connect();
          }, 2000 * reconnectAttemptsRef.current); // Exponential backoff
        }
      };
      
      websocket.onerror = (error) => {
        console.error('WebSocket error:', error);
        const { setConnectionStatus } = useChatStore.getState();
        setConnectionStatus(false, 'Connection error');
      };
      
    } catch (error) {
      console.error('Error creating WebSocket:', error);
      const { setConnectionStatus } = useChatStore.getState();
      setConnectionStatus(false, 'Failed to create connection');
    }
  }, [handleMessage]);
  
  const disconnect = useCallback(() => {
    if (reconnectTimeoutRef.current) {
      clearTimeout(reconnectTimeoutRef.current);
    }
    
    const { setWebSocket, setConnectionStatus } = useChatStore.getState();
    
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.close();
    }
    
    setWebSocket(null);
    setConnectionStatus(false);
  }, [ws]);
  
  const sendMessage = useCallback((message: any) => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(message));
    } else {
      console.error('WebSocket is not connected');
      const { setConnectionStatus } = useChatStore.getState();
      setConnectionStatus(false, 'Not connected');
    }
  }, [ws]);
  
  
  // Auto-connect on mount
  useEffect(() => {
    connect();
    
    // Cleanup on unmount
    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      disconnect();
    };
  }, []); // Empty dependency array to run only on mount/unmount
  
  return {
    connect,
    disconnect,
    sendMessage,
    isConnected: useChatStore(state => state.isConnected),
    connectionError: useChatStore(state => state.connectionError)
  };
};