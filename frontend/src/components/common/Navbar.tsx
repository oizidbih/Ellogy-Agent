import React from 'react';
import { Brain, Wifi, WifiOff } from 'lucide-react';
import { useChatStore } from '../../store/chatStore';

export const Navbar: React.FC = () => {
  const { isConnected, connectionError } = useChatStore();

  return (
    <nav className="bg-white shadow-sm border-b border-gray-200 px-6 py-4">
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-3">
          <Brain className="h-8 w-8 text-primary-600" />
          <div>
            <h1 className="text-xl font-bold text-gray-900">
              DeepResearchAgent
            </h1>
            <p className="text-sm text-gray-500">
              AI-Powered Research Assistant
            </p>
          </div>
        </div>
        
        <div className="flex items-center space-x-4">
          {/* Connection Status */}
          <div className="flex items-center space-x-2">
            {isConnected ? (
              <>
                <Wifi className="h-5 w-5 text-green-500" />
                <span className="text-sm text-green-600">Connected</span>
              </>
            ) : (
              <>
                <WifiOff className="h-5 w-5 text-red-500" />
                <span className="text-sm text-red-600">
                  {connectionError || 'Disconnected'}
                </span>
              </>
            )}
          </div>
          
          {/* User Avatar Placeholder */}
          <div className="h-8 w-8 bg-primary-100 rounded-full flex items-center justify-center">
            <span className="text-sm font-medium text-primary-600">U</span>
          </div>
        </div>
      </div>
    </nav>
  );
};