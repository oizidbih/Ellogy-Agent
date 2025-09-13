import React, { useState } from 'react';
import { 
  MessageSquare, 
  Settings, 
  Bot, 
  Wrench, 
  History,
  Plus,
  ChevronDown,
  ChevronRight
} from 'lucide-react';
import { useChatStore } from '../../store/chatStore';

export const Sidebar: React.FC = () => {
  const { currentSession, clearChat } = useChatStore();
  const [sectionsOpen, setSectionsOpen] = useState({
    chat: true,
    agents: false,
    tools: false,
    history: false
  });

  const toggleSection = (section: keyof typeof sectionsOpen) => {
    setSectionsOpen(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  const handleNewChat = () => {
    clearChat();
  };

  return (
    <div className="fixed left-0 top-16 h-full w-64 bg-white border-r border-gray-200 shadow-sm overflow-y-auto">
      <div className="p-4">
        
        {/* New Chat Button */}
        <button
          onClick={handleNewChat}
          className="w-full flex items-center justify-center space-x-2 bg-primary-600 hover:bg-primary-700 text-white px-4 py-2 rounded-lg transition-colors mb-6"
        >
          <Plus className="h-4 w-4" />
          <span>New Chat</span>
        </button>

        {/* Current Session Info */}
        {currentSession && (
          <div className="mb-6 p-3 bg-gray-50 rounded-lg">
            <h3 className="text-sm font-medium text-gray-700 mb-1">Current Session</h3>
            <p className="text-xs text-gray-500 truncate">
              {currentSession.session_id.substring(0, 8)}...
            </p>
            <div className="flex items-center mt-2">
              <div className={`w-2 h-2 rounded-full mr-2 ${
                currentSession.status === 'active' ? 'bg-green-500' : 'bg-gray-400'
              }`} />
              <span className="text-xs text-gray-600 capitalize">
                {currentSession.status}
              </span>
            </div>
          </div>
        )}

        {/* Navigation Sections */}
        <nav className="space-y-2">
          
          {/* Chat Section */}
          <div>
            <button
              onClick={() => toggleSection('chat')}
              className="w-full flex items-center justify-between p-2 text-gray-700 hover:bg-gray-100 rounded-lg"
            >
              <div className="flex items-center space-x-2">
                <MessageSquare className="h-4 w-4" />
                <span className="text-sm font-medium">Chat</span>
              </div>
              {sectionsOpen.chat ? (
                <ChevronDown className="h-4 w-4" />
              ) : (
                <ChevronRight className="h-4 w-4" />
              )}
            </button>
            
            {sectionsOpen.chat && (
              <div className="ml-6 mt-1 space-y-1">
                <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
                  Current Chat
                </button>
              </div>
            )}
          </div>

          {/* Agents Section */}
          <div>
            <button
              onClick={() => toggleSection('agents')}
              className="w-full flex items-center justify-between p-2 text-gray-700 hover:bg-gray-100 rounded-lg"
            >
              <div className="flex items-center space-x-2">
                <Bot className="h-4 w-4" />
                <span className="text-sm font-medium">Agents</span>
              </div>
              {sectionsOpen.agents ? (
                <ChevronDown className="h-4 w-4" />
              ) : (
                <ChevronRight className="h-4 w-4" />
              )}
            </button>
            
            {sectionsOpen.agents && (
              <div className="ml-6 mt-1 space-y-1">
                <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
                  Planning Agent
                </button>
                <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
                  Deep Researcher
                </button>
                <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
                  Browser Agent
                </button>
              </div>
            )}
          </div>

          {/* Tools Section */}
          <div>
            <button
              onClick={() => toggleSection('tools')}
              className="w-full flex items-center justify-between p-2 text-gray-700 hover:bg-gray-100 rounded-lg"
            >
              <div className="flex items-center space-x-2">
                <Wrench className="h-4 w-4" />
                <span className="text-sm font-medium">Tools</span>
              </div>
              {sectionsOpen.tools ? (
                <ChevronDown className="h-4 w-4" />
              ) : (
                <ChevronRight className="h-4 w-4" />
              )}
            </button>
            
            {sectionsOpen.tools && (
              <div className="ml-6 mt-1 space-y-1">
                <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
                  Web Search
                </button>
                <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
                  Code Executor
                </button>
                <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
                  File Reader
                </button>
              </div>
            )}
          </div>

          {/* History Section */}
          <div>
            <button
              onClick={() => toggleSection('history')}
              className="w-full flex items-center justify-between p-2 text-gray-700 hover:bg-gray-100 rounded-lg"
            >
              <div className="flex items-center space-x-2">
                <History className="h-4 w-4" />
                <span className="text-sm font-medium">History</span>
              </div>
              {sectionsOpen.history ? (
                <ChevronDown className="h-4 w-4" />
              ) : (
                <ChevronRight className="h-4 w-4" />
              )}
            </button>
            
            {sectionsOpen.history && (
              <div className="ml-6 mt-1 space-y-1">
                <button className="w-full text-left p-2 text-sm text-gray-600 hover:bg-gray-100 rounded-lg">
                  Recent Sessions
                </button>
              </div>
            )}
          </div>

          {/* Settings */}
          <button className="w-full flex items-center space-x-2 p-2 text-gray-700 hover:bg-gray-100 rounded-lg">
            <Settings className="h-4 w-4" />
            <span className="text-sm font-medium">Settings</span>
          </button>

        </nav>
      </div>
    </div>
  );
};