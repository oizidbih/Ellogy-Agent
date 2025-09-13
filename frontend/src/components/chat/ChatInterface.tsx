import React from 'react';
import { MessageList } from './MessageList';
import { MessageInput } from './MessageInput';
import { AgentStatus } from './AgentStatus';
import { useChatStore } from '../../store/chatStore';
import { useWebSocket } from '../../hooks/useWebSocket';

export const ChatInterface: React.FC = () => {
  const { isConnected, connectionError } = useChatStore();
  
  // Initialize WebSocket connection
  const { sendMessage } = useWebSocket();

  if (!isConnected) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center p-8">
          <div className="text-6xl mb-4">🔌</div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            Connection Lost
          </h2>
          <p className="text-gray-600 mb-4">
            {connectionError || 'Unable to connect to the server'}
          </p>
          <p className="text-sm text-gray-500">
            Attempting to reconnect...
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col bg-white rounded-lg shadow-sm">
      {/* Agent Status Bar */}
      <div className="border-b border-gray-200">
        <AgentStatus />
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-hidden">
        <MessageList />
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200">
        <MessageInput sendMessage={sendMessage} />
      </div>
    </div>
  );
};