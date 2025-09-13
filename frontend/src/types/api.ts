export interface TokenUsage {
  input_tokens: number;
  output_tokens: number;
}

export interface ToolCall {
  tool_name: string;
  parameters: Record<string, any>;
  result?: any;
  error?: string;
}

export interface AgentStep {
  step_number: number;
  step_type: 'planning' | 'action' | 'final_answer';
  content: string;
  tool_calls?: ToolCall[];
  token_usage?: TokenUsage;
  timestamp: string;
  timing?: {
    start_time?: number;
    end_time?: number;
  };
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: string;
  metadata?: Record<string, any>;
}

export interface SessionInfo {
  session_id: string;
  agent_id?: string;
  status: 'active' | 'completed' | 'error';
  created_at: string;
  updated_at: string;
  message_count: number;
  agent_config?: Record<string, any>;
}

export interface AgentInfo {
  agent_id: string;
  agent_type: string;
  model_id: string;
  status: 'active' | 'inactive' | 'error';
  created_at: string;
  tools: string[];
  description?: string;
}

export interface WebSocketMessage {
  type: 'agent_step' | 'tool_call' | 'agent_thinking' | 'final_answer' | 'error' | 'session_status' | 'session_history';
  data: any;
  timestamp: string;
  session_id?: string;
}

export interface AgentConfig {
  agent_type: string;
  model_id: string;
  tools: string[];
  max_steps: number;
  description?: string;
}

export interface ToolInfo {
  name: string;
  description: string;
  parameters: Record<string, any>;
  output_type: string;
}

export interface ModelInfo {
  model_id: string;
  provider: string;
  available: boolean;
  description?: string;
}