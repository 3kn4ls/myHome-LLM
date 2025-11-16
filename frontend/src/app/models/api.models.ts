/**
 * API Models - TypeScript interfaces for API requests and responses
 */

export interface GenerateRequest {
  prompt: string;
  max_tokens?: number;
  temperature?: number;
  system_prompt?: string;
}

export interface ToolCall {
  tool: string;
  params: any;
  result?: any;
  error?: string;
}

export interface GenerateResponse {
  text: string;
  metadata?: any;
  tool_calls?: ToolCall[];
}

export interface ToolCallRequest {
  tool: string;
  params: any;
}

export interface ToolCallResponse {
  result: any;
  error?: string;
}

export interface HealthResponse {
  status: string;
  version: string;
  services?: { [key: string]: string };
}

export interface ToolSchema {
  name: string;
  description: string;
  schema: any;
}

export interface ToolsListResponse {
  tools: ToolSchema[];
  count: number;
}

export interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp: Date;
  tool_calls?: ToolCall[];
}
