/**
 * Chat Component - Main UI for interacting with the LLM
 */
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api.service';
import { ChatMessage, GenerateRequest, ToolSchema } from '../../models/api.models';

@Component({
  selector: 'app-chat',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './chat.component.html',
  styleUrls: ['./chat.component.scss']
})
export class ChatComponent implements OnInit {
  messages: ChatMessage[] = [];
  currentPrompt: string = '';
  isLoading: boolean = false;
  error: string | null = null;
  backendStatus: string = 'unknown';
  availableTools: ToolSchema[] = [];

  // Settings
  maxTokens: number = 256;
  temperature: number = 0.7;

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.checkHealth();
    this.loadTools();
  }

  /**
   * Check backend health status
   */
  checkHealth(): void {
    this.apiService.health().subscribe({
      next: (response) => {
        this.backendStatus = response.status;
        console.log('Backend health:', response);
      },
      error: (error) => {
        this.backendStatus = 'error';
        console.error('Health check failed:', error);
      }
    });
  }

  /**
   * Load available MCP tools
   */
  loadTools(): void {
    this.apiService.listTools().subscribe({
      next: (response) => {
        this.availableTools = response.tools;
        console.log(`Loaded ${response.count} tools`);
      },
      error: (error) => {
        console.error('Failed to load tools:', error);
      }
    });
  }

  /**
   * Send a message to the LLM
   */
  sendMessage(): void {
    if (!this.currentPrompt.trim()) {
      return;
    }

    // Add user message to chat
    const userMessage: ChatMessage = {
      role: 'user',
      content: this.currentPrompt,
      timestamp: new Date()
    };
    this.messages.push(userMessage);

    // Prepare request
    const request: GenerateRequest = {
      prompt: this.currentPrompt,
      max_tokens: this.maxTokens,
      temperature: this.temperature
    };

    // Clear prompt and set loading state
    this.currentPrompt = '';
    this.isLoading = true;
    this.error = null;

    // Call API
    this.apiService.generate(request).subscribe({
      next: (response) => {
        // Add assistant response to chat
        const assistantMessage: ChatMessage = {
          role: 'assistant',
          content: response.text,
          timestamp: new Date(),
          tool_calls: response.tool_calls
        };
        this.messages.push(assistantMessage);
        this.isLoading = false;
      },
      error: (error) => {
        this.error = error.message;
        this.isLoading = false;

        // Add error message to chat
        const errorMessage: ChatMessage = {
          role: 'assistant',
          content: `Error: ${error.message}`,
          timestamp: new Date()
        };
        this.messages.push(errorMessage);
      }
    });
  }

  /**
   * Clear chat history
   */
  clearChat(): void {
    this.messages = [];
    this.error = null;
  }

  /**
   * Handle Enter key press in textarea
   */
  onKeyPress(event: KeyboardEvent): void {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      this.sendMessage();
    }
  }

  /**
   * Format timestamp for display
   */
  formatTime(date: Date): string {
    return date.toLocaleTimeString();
  }
}
