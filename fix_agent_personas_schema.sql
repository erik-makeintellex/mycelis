-- Fix AgentPersona table schema to match model definition
ALTER TABLE agent_personas 
ADD COLUMN IF NOT EXISTS default_provider VARCHAR(50) DEFAULT 'ollama',
ADD COLUMN IF NOT EXISTS default_model VARCHAR(100) DEFAULT 'llama3.1:latest',
ADD COLUMN IF NOT EXISTS model_parameters JSONB DEFAULT '{}',
ADD COLUMN IF NOT EXISTS category VARCHAR(100),
ADD COLUMN IF NOT EXISTS tags TEXT[],
ADD COLUMN IF NOT EXISTS usage_count INTEGER DEFAULT 0,
ADD COLUMN IF NOT EXISTS last_used_at TIMESTAMPTZ,
ADD COLUMN IF NOT EXISTS is_system BOOLEAN DEFAULT FALSE,
ADD COLUMN IF NOT EXISTS created_by VARCHAR(255);

-- Update existing NOT NULL columns if they exist
ALTER TABLE agent_personas ALTER COLUMN allowed_tools SET NOT NULL;
ALTER TABLE agent_personas ALTER COLUMN created_at SET NOT NULL;
ALTER TABLE agent_personas ALTER COLUMN updated_at SET NOT NULL;

-- Add indexes
CREATE INDEX IF NOT EXISTS ix_agent_personas_category ON agent_personas(category);
CREATE INDEX IF NOT EXISTS ix_agent_personas_is_active ON agent_personas(is_active);
CREATE INDEX IF NOT EXISTS ix_agent_personas_name ON agent_personas(name);
CREATE INDEX IF NOT EXISTS ix_agent_personas_persona_id ON agent_personas(persona_id);