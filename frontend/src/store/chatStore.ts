import { create } from 'zustand';
import { ChatMessage, AgentStep, SessionInfo } from '../types/api';

interface ChatState {
  // Current session
  currentSession: SessionInfo | null;
  
  // Messages and steps
  messages: ChatMessage[];
  agentSteps: AgentStep[];
  
  // Agent status
  isAgentThinking: boolean;
  currentThought: string;
  
  // Connection status
  isConnected: boolean;
  connectionError: string | null;
  
  // WebSocket instance
  ws: WebSocket | null;
  
  // Actions
  setCurrentSession: (session: SessionInfo | null) => void;
  addMessage: (message: ChatMessage) => void;
  addAgentStep: (step: AgentStep) => void;
  setAgentThinking: (thinking: boolean, thought?: string) => void;
  setConnectionStatus: (connected: boolean, error?: string) => void;
  setWebSocket: (ws: WebSocket | null) => void;
  clearChat: () => void;
  loadSessionHistory: (messages: ChatMessage[]) => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  // Initial state
  currentSession: null,
  messages: [],
  agentSteps: [],
  isAgentThinking: false,
  currentThought: '',
  isConnected: false,
  connectionError: null,
  ws: null,
  
  // Actions
  setCurrentSession: (session) => 
    set({ currentSession: session }),
  
  addMessage: (message) => 
    set(state => ({ 
      messages: [...state.messages, message] 
    })),
  
  addAgentStep: (step) =>
    set(state => ({
      agentSteps: [...state.agentSteps, step]
    })),
  
  setAgentThinking: (thinking, thought = '') =>
    set({ 
      isAgentThinking: thinking, 
      currentThought: thought 
    }),
  
  setConnectionStatus: (connected, error) =>
    set({ 
      isConnected: connected, 
      connectionError: error || null 
    }),
  
  setWebSocket: (ws) =>
    set({ ws }),
  
  clearChat: () =>
    set({
      messages: [],
      agentSteps: [],
      isAgentThinking: false,
      currentThought: '',
      currentSession: null
    }),
  
  loadSessionHistory: (messages) =>
    set({ messages })
}));