/**
 * Ollama Service - Direct integration with Ollama API
 *
 * Provides connectivity testing and model fetching for local/network Ollama instances
 */

export interface OllamaModel {
  name: string;
  model: string;
  modified_at: string;
  size: number;
  digest: string;
  details: {
    parent_model: string;
    format: string;
    family: string;
    families: string[];
    parameter_size: string;
    quantization_level: string;
  };
}

export interface OllamaModelsResponse {
  models: OllamaModel[];
}

export interface OllamaHealthResponse {
  status: 'healthy' | 'down';
  version?: string;
  response_time_ms?: number;
}

class OllamaService {
  private getBaseUrl(host: string, port: number): string {
    return `http://${host}:${port}`;
  }

  /**
   * Test connectivity to Ollama server
   */
  async testConnection(host: string, port: number): Promise<OllamaHealthResponse> {
    const baseUrl = this.getBaseUrl(host, port);
    const startTime = Date.now();

    try {
      const response = await fetch(`${baseUrl}/api/version`, {
        method: 'GET',
        signal: AbortSignal.timeout(5000) // 5 second timeout
      });

      const responseTime = Date.now() - startTime;

      if (response.ok) {
        const data = await response.json();
        return {
          status: 'healthy',
          version: data.version,
          response_time_ms: responseTime
        };
      } else {
        return { status: 'down' };
      }
    } catch (error) {
      console.error('Ollama connection test failed:', error);
      return { status: 'down' };
    }
  }

  /**
   * Fetch available models from Ollama server
   */
  async fetchModels(host: string, port: number): Promise<OllamaModel[]> {
    const baseUrl = this.getBaseUrl(host, port);

    try {
      const response = await fetch(`${baseUrl}/api/tags`, {
        method: 'GET',
        signal: AbortSignal.timeout(10000) // 10 second timeout
      });

      if (response.ok) {
        const data: OllamaModelsResponse = await response.json();
        return data.models || [];
      } else {
        console.error('Failed to fetch Ollama models:', response.status);
        return [];
      }
    } catch (error) {
      console.error('Error fetching Ollama models:', error);
      return [];
    }
  }

  /**
   * Convert Ollama model to our internal format
   */
  convertToInternalFormat(ollamaModel: OllamaModel) {
    const parameterSize = ollamaModel.details.parameter_size;
    const capabilities = this.inferCapabilities(ollamaModel);
    const contextLength = this.inferContextLength(ollamaModel);

    return {
      model_id: ollamaModel.name,
      display_name: this.getDisplayName(ollamaModel),
      context_length: contextLength,
      capabilities
    };
  }

  private getDisplayName(model: OllamaModel): string {
    // Convert model names to friendly display names
    const name = model.name;
    const parts = name.split(':');
    const baseName = parts[0];
    const variant = parts[1] || '';

    // Map common models to display names
    const nameMap: Record<string, string> = {
      'qwen2.5-coder': 'Qwen2.5 Coder',
      'llama3.1': 'Llama 3.1',
      'deepseek-coder-v2': 'DeepSeek Coder v2',
      'deepseek-r1': 'DeepSeek R1',
      'qwen3': 'Qwen3',
      'llava': 'LLaVA',
      'mixtral': 'Mixtral'
    };

    const displayBase = nameMap[baseName] || baseName.charAt(0).toUpperCase() + baseName.slice(1);
    const paramSize = model.details.parameter_size;

    if (variant && variant !== 'latest') {
      return `${displayBase} ${variant.toUpperCase()} (${paramSize})`;
    } else {
      return `${displayBase} (${paramSize})`;
    }
  }

  private inferCapabilities(model: OllamaModel): string[] {
    const name = model.name.toLowerCase();
    const families = model.details.families || [];

    const capabilities = ['chat']; // All models support chat

    if (name.includes('coder') || name.includes('code')) {
      capabilities.push('code');
    }

    if (name.includes('instruct')) {
      capabilities.push('instruct');
    }

    if (name.includes('vision') || families.includes('clip')) {
      capabilities.push('vision');
    }

    if (name.includes('embed')) {
      capabilities.push('embedding');
    }

    if (!name.includes('embed')) {
      capabilities.push('completion');
    }

    return capabilities;
  }

  private inferContextLength(model: OllamaModel): number {
    const name = model.name.toLowerCase();

    // Known context lengths for different model families
    if (name.includes('qwen2.5') || name.includes('qwen3')) {
      return 32768;
    }

    if (name.includes('llama3.1')) {
      return 128000;
    }

    if (name.includes('deepseek-r1')) {
      return 8192;
    }

    if (name.includes('deepseek-coder-v2')) {
      return 16384;
    }

    // Default context length
    return 4096;
  }
}

export const ollamaService = new OllamaService();
export default ollamaService;