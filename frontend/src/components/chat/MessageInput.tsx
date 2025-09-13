import React, { useState, useRef } from 'react';
import { Send, Paperclip, Square } from 'lucide-react';
import { useChatStore } from '../../store/chatStore';

interface MessageInputProps {
  sendMessage: (message: any) => void;
}

export const MessageInput: React.FC<MessageInputProps> = ({ sendMessage }) => {
  const [message, setMessage] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const textareaRef = useRef<HTMLTextAreaElement>(null);
  
  const { 
    currentSession, 
    isAgentThinking, 
    isConnected, 
    addMessage 
  } = useChatStore();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (!message.trim() || isSubmitting || isAgentThinking || !isConnected) {
      return;
    }

    const userMessage = message.trim();
    setMessage('');
    setIsSubmitting(true);

    // Add user message to store immediately
    addMessage({
      role: 'user',
      content: userMessage,
      timestamp: new Date().toISOString()
    });

    try {
      // Send message through WebSocket
      sendMessage({
        type: 'chat_message',
        data: {
          message: userMessage,
          session_id: currentSession?.session_id
        }
      });
    } catch (error) {
      console.error('Error sending message:', error);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleTextareaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setMessage(e.target.value);
    
    // Auto-resize textarea
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${textareaRef.current.scrollHeight}px`;
    }
  };

  const isDisabled = !isConnected || isSubmitting || isAgentThinking;
  const placeholder = !isConnected 
    ? 'Connecting...'
    : isAgentThinking 
    ? 'Agent is thinking...'
    : 'Type your message here...';

  return (
    <div className="p-4">
      <form onSubmit={handleSubmit} className="flex items-end space-x-3">
        
        {/* Attachment Button */}
        <button
          type="button"
          className="flex-shrink-0 p-2 text-gray-400 hover:text-gray-600 transition-colors disabled:opacity-50"
          disabled={isDisabled}
          title="Attach files (coming soon)"
        >
          <Paperclip className="h-5 w-5" />
        </button>

        {/* Message Input */}
        <div className="flex-1 relative">
          <textarea
            ref={textareaRef}
            value={message}
            onChange={handleTextareaChange}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            disabled={isDisabled}
            rows={1}
            className="w-full resize-none border border-gray-300 rounded-lg px-4 py-3 pr-12 focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent disabled:bg-gray-100 disabled:text-gray-500 max-h-32"
            style={{ minHeight: '48px' }}
          />
          
          {/* Character count (optional) */}
          {message.length > 100 && (
            <div className="absolute -top-6 right-0 text-xs text-gray-500">
              {message.length} characters
            </div>
          )}
        </div>

        {/* Send/Stop Button */}
        <button
          type={isAgentThinking ? 'button' : 'submit'}
          disabled={isDisabled && !isAgentThinking}
          className={`flex-shrink-0 p-3 rounded-lg transition-colors ${
            isAgentThinking
              ? 'bg-red-600 hover:bg-red-700 text-white'
              : !message.trim() || isDisabled
              ? 'bg-gray-300 text-gray-500 cursor-not-allowed'
              : 'bg-primary-600 hover:bg-primary-700 text-white'
          }`}
          title={isAgentThinking ? 'Stop generation' : 'Send message'}
        >
          {isSubmitting ? (
            <div className="loading-dots text-white">
              <span></span>
              <span></span>
              <span></span>
            </div>
          ) : isAgentThinking ? (
            <Square className="h-5 w-5" />
          ) : (
            <Send className="h-5 w-5" />
          )}
        </button>
      </form>

      {/* Helpful hints */}
      <div className="mt-2 text-xs text-gray-500 text-center">
        Press Enter to send, Shift+Enter for new line
        {!isConnected && ' • Waiting for connection...'}
      </div>
    </div>
  );
};