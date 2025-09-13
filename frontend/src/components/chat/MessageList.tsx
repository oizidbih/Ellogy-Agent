import React, { useEffect, useRef } from 'react';
import ReactMarkdown from 'react-markdown';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { tomorrow } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { User, Bot, Clock } from 'lucide-react';
import { useChatStore } from '../../store/chatStore';
import { AgentStep } from '../../types/api';

interface MessageComponentProps {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  metadata?: Record<string, any>;
}

const MessageComponent: React.FC<MessageComponentProps> = ({ 
  role, 
  content, 
  timestamp,
  metadata 
}) => {
  const isUser = role === 'user';
  const isError = metadata?.error;

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}>
      <div className={`max-w-3xl flex ${isUser ? 'flex-row-reverse' : 'flex-row'} items-start space-x-3`}>
        
        {/* Avatar */}
        <div className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
          isUser ? 'bg-primary-600 ml-3' : 'bg-gray-600 mr-3'
        }`}>
          {isUser ? (
            <User className="w-4 h-4 text-white" />
          ) : (
            <Bot className="w-4 h-4 text-white" />
          )}
        </div>

        {/* Message Content */}
        <div className={`px-4 py-3 rounded-2xl ${
          isUser 
            ? 'bg-primary-600 text-white rounded-br-sm' 
            : isError
            ? 'bg-red-50 text-red-900 border border-red-200 rounded-bl-sm'
            : 'bg-gray-100 text-gray-900 rounded-bl-sm'
        }`}>
          {isUser ? (
            <p className="whitespace-pre-wrap">{content}</p>
          ) : (
            <div className="prose prose-sm max-w-none">
              <ReactMarkdown
                components={{
                  code({ node, inline, className, children, ...props }) {
                    const match = /language-(\w+)/.exec(className || '');
                    return !inline && match ? (
                      <SyntaxHighlighter
                        style={tomorrow as any}
                        language={match[1]}
                        PreTag="div"
                        className="rounded-md"
                        {...props}
                      >
                        {String(children).replace(/\n$/, '')}
                      </SyntaxHighlighter>
                    ) : (
                      <code className={`${className} bg-gray-200 px-1 py-0.5 rounded text-sm`} {...props}>
                        {children}
                      </code>
                    );
                  }
                }}
              >
                {content}
              </ReactMarkdown>
            </div>
          )}
          
          {/* Timestamp */}
          <div className={`flex items-center mt-2 text-xs ${
            isUser ? 'text-primary-200' : 'text-gray-500'
          }`}>
            <Clock className="w-3 h-3 mr-1" />
            {new Date(timestamp).toLocaleTimeString()}
          </div>
        </div>
      </div>
    </div>
  );
};

interface AgentStepComponentProps {
  step: AgentStep;
}

const AgentStepComponent: React.FC<AgentStepComponentProps> = ({ step }) => {
  const getStepIcon = () => {
    switch (step.step_type) {
      case 'planning':
        return '🧠';
      case 'action':
        return '⚡';
      case 'final_answer':
        return '✅';
      default:
        return '🔄';
    }
  };

  const getStepColor = () => {
    switch (step.step_type) {
      case 'planning':
        return 'bg-blue-50 border-blue-200 text-blue-900';
      case 'action':
        return 'bg-yellow-50 border-yellow-200 text-yellow-900';
      case 'final_answer':
        return 'bg-green-50 border-green-200 text-green-900';
      default:
        return 'bg-gray-50 border-gray-200 text-gray-900';
    }
  };

  return (
    <div className={`mx-4 my-2 p-3 rounded-lg border ${getStepColor()}`}>
      <div className="flex items-start space-x-2">
        <div className="text-lg">{getStepIcon()}</div>
        <div className="flex-1">
          <div className="flex items-center justify-between mb-1">
            <h4 className="font-medium capitalize">
              Step {step.step_number}: {step.step_type.replace('_', ' ')}
            </h4>
            {step.timing && (
              <span className="text-xs opacity-75">
                {step.timing.end_time && step.timing.start_time 
                  ? `${((step.timing.end_time - step.timing.start_time) / 1000).toFixed(1)}s`
                  : 'In progress...'
                }
              </span>
            )}
          </div>
          
          <div className="text-sm">
            <ReactMarkdown>{step.content}</ReactMarkdown>
          </div>
          
          {step.tool_calls && step.tool_calls.length > 0 && (
            <div className="mt-2 space-y-1">
              <h5 className="font-medium text-xs uppercase tracking-wide opacity-75">Tool Calls</h5>
              {step.tool_calls.map((tool, idx) => (
                <div key={idx} className="bg-white bg-opacity-50 p-2 rounded text-xs">
                  <div className="font-mono font-medium">{tool.tool_name}</div>
                  {tool.error && (
                    <div className="text-red-600 mt-1">Error: {tool.error}</div>
                  )}
                </div>
              ))}
            </div>
          )}
          
          {step.token_usage && (
            <div className="mt-2 text-xs opacity-75">
              Tokens: {step.token_usage.input_tokens} in / {step.token_usage.output_tokens} out
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export const MessageList: React.FC = () => {
  const { messages, agentSteps, isAgentThinking, currentThought } = useChatStore();
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, agentSteps, isAgentThinking]);

  const hasContent = messages.length > 0 || agentSteps.length > 0 || isAgentThinking;

  if (!hasContent) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center p-8">
          <div className="text-6xl mb-4">🧠</div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            Welcome to DeepResearchAgent
          </h2>
          <p className="text-gray-600 mb-4">
            Ask me anything and I'll help you research, analyze, and solve problems.
          </p>
          <div className="text-sm text-gray-500">
            I can use web search, code execution, and various analysis tools to assist you.
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full overflow-y-auto p-4">
      <div className="max-w-4xl mx-auto">
        
        {/* Messages and Agent Steps Interlaced */}
        {messages.map((message, index) => (
          <MessageComponent
            key={`message-${index}`}
            role={message.role}
            content={message.content}
            timestamp={message.timestamp}
            metadata={message.metadata}
          />
        ))}
        
        {/* Recent Agent Steps */}
        {agentSteps.map((step, index) => (
          <AgentStepComponent
            key={`step-${index}`}
            step={step}
          />
        ))}
        
        {/* Thinking Indicator */}
        {isAgentThinking && (
          <div className="flex justify-start mb-4">
            <div className="max-w-3xl flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gray-600 flex items-center justify-center mr-3">
                <Bot className="w-4 h-4 text-white" />
              </div>
              
              <div className="px-4 py-3 bg-gray-100 rounded-2xl rounded-bl-sm">
                <div className="flex items-center space-x-2">
                  <div className="loading-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                  </div>
                  <span className="text-sm text-gray-600">
                    {currentThought || 'Thinking...'}
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>
    </div>
  );
};