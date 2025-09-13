import React from 'react';
import { Bot, Brain, Zap, CheckCircle, AlertCircle } from 'lucide-react';
import { useChatStore } from '../../store/chatStore';

export const AgentStatus: React.FC = () => {
  const { 
    currentSession, 
    isAgentThinking, 
    currentThought, 
    agentSteps,
    isConnected 
  } = useChatStore();

  const getStatusInfo = () => {
    if (!isConnected) {
      return {
        icon: AlertCircle,
        text: 'Disconnected',
        color: 'text-red-600',
        bg: 'bg-red-50',
        border: 'border-red-200'
      };
    }

    if (isAgentThinking) {
      return {
        icon: Brain,
        text: currentThought || 'Thinking...',
        color: 'text-blue-600',
        bg: 'bg-blue-50',
        border: 'border-blue-200'
      };
    }

    if (agentSteps.length > 0) {
      const lastStep = agentSteps[agentSteps.length - 1];
      if (lastStep.step_type === 'final_answer') {
        return {
          icon: CheckCircle,
          text: 'Task completed',
          color: 'text-green-600',
          bg: 'bg-green-50',
          border: 'border-green-200'
        };
      } else {
        return {
          icon: Zap,
          text: `Step ${lastStep.step_number}: ${lastStep.step_type.replace('_', ' ')}`,
          color: 'text-yellow-600',
          bg: 'bg-yellow-50',
          border: 'border-yellow-200'
        };
      }
    }

    return {
      icon: Bot,
      text: 'Ready to help',
      color: 'text-gray-600',
      bg: 'bg-gray-50',
      border: 'border-gray-200'
    };
  };

  const status = getStatusInfo();
  const Icon = status.icon;

  return (
    <div className={`px-4 py-3 border ${status.border} ${status.bg}`}>
      <div className="flex items-center justify-between">
        
        {/* Agent Status */}
        <div className="flex items-center space-x-3">
          <div className={`p-2 rounded-full ${status.bg}`}>
            <Icon className={`h-4 w-4 ${status.color}`} />
          </div>
          
          <div>
            <div className="flex items-center space-x-2">
              <span className={`font-medium ${status.color}`}>
                DeepResearchAgent
              </span>
              {isAgentThinking && (
                <div className="loading-dots">
                  <span className={status.color}></span>
                  <span className={status.color}></span>
                  <span className={status.color}></span>
                </div>
              )}
            </div>
            <p className="text-sm text-gray-600">{status.text}</p>
          </div>
        </div>

        {/* Session Info */}
        {currentSession && (
          <div className="text-right">
            <div className="text-sm font-medium text-gray-700">
              Session Active
            </div>
            <div className="text-xs text-gray-500">
              {currentSession.session_id.substring(0, 8)}...
            </div>
          </div>
        )}
      </div>

      {/* Progress Bar for Multi-Step Processes */}
      {agentSteps.length > 0 && isAgentThinking && (
        <div className="mt-3">
          <div className="flex items-center space-x-2">
            <span className="text-xs text-gray-500">Progress:</span>
            <div className="flex-1 bg-gray-200 rounded-full h-2">
              <div 
                className="bg-primary-500 h-2 rounded-full transition-all duration-300"
                style={{ width: `${Math.min((agentSteps.length / 10) * 100, 90)}%` }}
              />
            </div>
            <span className="text-xs text-gray-500">
              Step {agentSteps.length}
            </span>
          </div>
        </div>
      )}
    </div>
  );
};