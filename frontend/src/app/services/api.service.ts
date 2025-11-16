/**
 * API Service - Handles all HTTP requests to the FastAPI backend
 */
import { Injectable } from '@angular/core';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { Observable, throwError } from 'rxjs';
import { catchError, map } from 'rxjs/operators';
import {
  GenerateRequest,
  GenerateResponse,
  ToolCallRequest,
  ToolCallResponse,
  HealthResponse,
  ToolsListResponse
} from '../models/api.models';

@Injectable({
  providedIn: 'root'
})
export class ApiService {
  private readonly baseUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  /**
   * Health check endpoint
   */
  health(): Observable<HealthResponse> {
    return this.http.get<HealthResponse>(`${this.baseUrl}/health`)
      .pipe(catchError(this.handleError));
  }

  /**
   * Generate text using LLM
   */
  generate(request: GenerateRequest): Observable<GenerateResponse> {
    return this.http.post<GenerateResponse>(`${this.baseUrl}/generate`, request)
      .pipe(catchError(this.handleError));
  }

  /**
   * List all available MCP tools
   */
  listTools(): Observable<ToolsListResponse> {
    return this.http.get<ToolsListResponse>(`${this.baseUrl}/mcp/tools`)
      .pipe(catchError(this.handleError));
  }

  /**
   * Call an MCP tool directly
   */
  callTool(request: ToolCallRequest): Observable<ToolCallResponse> {
    return this.http.post<ToolCallResponse>(`${this.baseUrl}/mcp/call`, request)
      .pipe(catchError(this.handleError));
  }

  /**
   * Handle HTTP errors
   */
  private handleError(error: HttpErrorResponse): Observable<never> {
    let errorMessage = 'An error occurred';

    if (error.error instanceof ErrorEvent) {
      // Client-side error
      errorMessage = `Error: ${error.error.message}`;
    } else {
      // Server-side error
      errorMessage = `Error Code: ${error.status}\nMessage: ${error.message}`;
      if (error.error?.detail) {
        errorMessage += `\nDetail: ${error.error.detail}`;
      }
    }

    console.error(errorMessage);
    return throwError(() => new Error(errorMessage));
  }
}
