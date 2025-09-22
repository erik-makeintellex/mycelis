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
  status: 'healthy' | 'degraded' | 'down';
  version?: string;
  response_time_ms?: number;
  issue?: string;
}

class OllamaService {
  private getBaseUrl(host: string, port: number): string {
    return `http://${host}:${port}`;
  }

  /**
   * Test connectivity to Ollama server with three-tier health check
   */
  async testConnection(host: string, port: number): Promise<OllamaHealthResponse> {
    const baseUrl = this.getBaseUrl(host, port);
    const startTime = Date.now();

    console.log(`🔍 Starting three-tier health check for: ${baseUrl}`);

    try {
      // TIER 1: Basic Connectivity Test
      console.log(`📡 Tier 1: Testing basic connectivity to ${baseUrl}/api/version`);
      const versionResponse = await fetch(`${baseUrl}/api/version`, {
        method: 'GET',
        signal: AbortSignal.timeout(5000)
      });

      if (!versionResponse.ok) {
        console.log(`❌ Tier 1 failed: HTTP ${versionResponse.status}`);
        return { status: 'down' };
      }

      const versionData = await versionResponse.json();
      console.log(`✅ Tier 1 passed: Ollama v${versionData.version} responding`);

      // TIER 2: Model Availability Test
      console.log(`📊 Tier 2: Testing model availability at ${baseUrl}/api/tags`);
      const modelsResponse = await fetch(`${baseUrl}/api/tags`, {
        method: 'GET',
        signal: AbortSignal.timeout(5000)
      });

      if (!modelsResponse.ok) {
        console.log(`❌ Tier 2 failed: HTTP ${modelsResponse.status}`);
        return { status: 'down' };
      }

      const modelsData = await modelsResponse.json();
      const modelCount = modelsData.models?.length || 0;
      console.log(`📊 Tier 2 passed: ${modelCount} models available`);

      if (modelCount === 0) {
        console.log(`⚠️ No models installed - marking as degraded`);
        return {
          status: 'degraded',
          version: versionData.version,
          response_time_ms: Date.now() - startTime,
          issue: 'No models available'
        };
      }

      // TIER 3: Functional Test - Try to use the first available model
      const firstModel = modelsData.models[0];
      console.log(`🧪 Tier 3: Testing model functionality with ${firstModel.name}`);

      const functionalStartTime = Date.now();
      const generateResponse = await fetch(`${baseUrl}/api/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          model: firstModel.name,
          prompt: 'Hi',
          stream: false
        }),
        signal: AbortSignal.timeout(3000) // Short timeout for functional test
      });

      const functionalTime = Date.now() - functionalStartTime;
      const totalTime = Date.now() - startTime;

      if (generateResponse.ok) {
        console.log(`✅ Tier 3 passed: Model functional in ${functionalTime}ms`);
        return {
          status: 'healthy',
          version: versionData.version,
          response_time_ms: totalTime
        };
      } else {
        console.log(`⚠️ Tier 3 failed: Model not responding (HTTP ${generateResponse.status})`);
        return {
          status: 'degraded',
          version: versionData.version,
          response_time_ms: totalTime,
          issue: 'Models not loaded or unresponsive'
        };
      }

    } catch (error) {
      const totalTime = Date.now() - startTime;
      console.error('❌ Health check failed:', error);
      console.log(`🔧 Error: ${error.constructor.name} - ${error.message}`);

      // If it's a timeout during functional test, models aren't loaded
      if (error.name === 'TimeoutError' || error.message.includes('timeout')) {
        console.log(`⚠️ Timeout detected - likely no models loaded, marking as degraded`);
        return {
          status: 'degraded',
          issue: 'Connection timeout - models may not be loaded'
        };
      }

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