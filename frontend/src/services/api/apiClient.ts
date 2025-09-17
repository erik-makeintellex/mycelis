/**
 * Axios client configuration with interceptors for API communication.
 *
 * Provides a configured Axios instance with request/response interceptors
 * for logging, correlation IDs, and consistent error handling. This is the
 * foundation for all API communication in the application.
 *
 * Key Features:
 * - Request correlation IDs for distributed tracing
 * - Comprehensive request/response logging
 * - Automatic error transformation to ApiError format
 * - Environment-based configuration
 *
 * @returns {AxiosInstance} Configured axios client for API requests
 */

import axios, { AxiosResponse, AxiosError } from 'axios';
import type { ApiError } from '../types';

// API Configuration
const API_BASE_URL = (import.meta.env?.VITE_API_URL as string) || 'http://localhost:9000';
const API_VERSION = '/api/v1';

// Create axios instance with default configuration
export const apiClient = axios.create({
  baseURL: `${API_BASE_URL}${API_VERSION}`,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging and correlation IDs
apiClient.interceptors.request.use(
  (config) => {
    // Add correlation ID for request tracking
    const correlationId = crypto.randomUUID();
    config.headers['x-correlation-id'] = correlationId;

    console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`, {
      correlationId,
      data: config.data,
    });

    return config;
  },
  (error) => {
    console.error('[API Request Error]', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response: AxiosResponse) => {
    console.log(`[API Response] ${response.status} ${response.config.url}`, {
      correlationId: response.config.headers['x-correlation-id'],
    });
    return response;
  },
  (error: AxiosError<ApiError>) => {
    console.error('[API Response Error]', {
      status: error.response?.status,
      data: error.response?.data,
      correlationId: error.config?.headers?.['x-correlation-id'],
    });

    // Transform API errors to consistent format
    if (error.response?.data) {
      const apiError: ApiError = {
        detail: error.response.data.detail || 'An error occurred',
        status: error.response.status,
      };
      return Promise.reject(apiError);
    }

    return Promise.reject(error);
  }
);