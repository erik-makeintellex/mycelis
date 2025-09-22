# MYCELIS Platform

**AI Workforce Orchestration Platform for Enterprise**

[![License](https://img.shields.io/badge/license-Proprietary-red.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com)
[![TypeScript](https://img.shields.io/badge/TypeScript-5+-blue.svg)](https://typescriptlang.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://postgresql.org)

## Overview

MYCELIS is a self-hosted AI Workforce Platform that enables business leaders to deploy and manage specialized AI Teams for complex business functions. Built with security-first architecture supporting local, self-hosted, and cloud AI models.

### Key Features

- 🤖 **AI Agent Orchestration**: Deploy specialized AI teams with custom personas and capabilities
- 🔒 **Security-First Design**: Local models prioritized, zero external dependencies option
- 🏢 **Enterprise-Ready**: Air-gapped deployment, RBAC, audit logging, compliance frameworks
- 📊 **Professional Results**: Built-in QA agents ensure business-grade output quality
- 🔧 **Model Agnostic**: Support for Ollama, vLLM, LM Studio, OpenAI, Anthropic, and more
- 🖥️ **Backend Connection Management**: Multi-provider AI backend health monitoring and configuration
- 📈 **Scalable Architecture**: Stateless services with horizontal scaling capabilities
- 🛡️ **Intelligent Health Checks**: Three-tier monitoring for service connectivity, model availability, and functional inference

## Quick Start

### Prerequisites

- Docker 20.10+ and Docker Compose v2
- Git
- 4GB+ RAM, 10GB+ disk space
- (Optional) Ollama for local AI models

### 1. Clone and Setup

```bash
git clone <repository-url>
cd mycelis
cp .env.production.template .env
```

### 2. Configure Environment

Edit `.env` with your settings:

```bash
# Security
SECRET_KEY=your_super_secure_secret_key_here
POSTGRES_PASSWORD=your_secure_database_password

# AI Configuration  
AI_MODE=local          # local, cloud, hybrid
OLLAMA_URL=http://host.docker.internal:11434

# Deployment
ENVIRONMENT=production
AIR_GAPPED=false      # Set to true for air-gapped deployment
```

### 3. Start Platform

```bash
# Start all services
make up

# Or start with development tools
make up-dev

# Check status
make status
make health
```

### 4. Access Platform

- **Application**: http://localhost:5173 (Frontend)
- **API**: http://localhost:9000 (Backend)
- **API Docs**: http://localhost:9000/docs
- **Database Admin**: http://localhost:8082 (dev mode)

### 5. Configure AI Backends

1. Navigate to Settings → Backend Connections
2. Add your AI providers (Ollama, vLLM, LM Studio, External APIs)
3. Test connectivity and health status
4. Select models for each connection

## Architecture

### System Components

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │  AI Models      │
│   React + TS    │◄──►│   FastAPI       │◄──►│  Ollama/Cloud   │
│   Port 5173     │    │   Port 9000     │    │  Configurable   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                        │                        │
         │              ┌─────────────────┐               │
         └──────────────►│   PostgreSQL    │◄──────────────┘
                        │   Port 5432     │
                        └─────────────────┘
                                 │
         ┌─────────────────┐    │    ┌─────────────────┐
         │     Redis       │◄───┼───►│     NATS        │
         │   Port 6379     │    │    │   Port 4222     │
         │   (Cache)       │    │    │  (Messaging)    │
         └─────────────────┘    │    └─────────────────┘
                                │
                     ┌─────────────────┐
                     │   Persistent    │
                     │    Volumes      │
                     └─────────────────┘
```

### Service Definitions

| Service | Purpose | Port | Dependencies |
|---------|---------|------|--------------|
| **mycelis-command** | FastAPI backend, Agent Runtime | 9000 | postgres, redis, nats |
| **postgres** | Primary database, team/task persistence | 5432 | - |
| **redis** | Caching, session store, real-time data | 6379 | - |
| **nats** | Message queue, event streaming | 4222, 8222 | - |
| **adminer** | Database admin interface (dev) | 8082 | postgres |
| **redis-commander** | Redis admin interface (dev) | 8081 | redis |

## Development

### Setup Development Environment

```bash
# Install backend dependencies
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Install frontend dependencies  
cd frontend
npm install
```

### Common Development Tasks

```bash
# Start development environment
make up-dev

# Run tests
make test                 # Backend tests
make test-watch          # Watch mode
make validate-frontend   # Frontend validation

# Code quality
make lint                # Lint all code
make lint-backend       # Backend only
make lint-frontend      # Frontend only

# Database operations
make db-shell           # Access PostgreSQL
make db-migrate         # Run migrations
make db-reset          # Reset database (destructive!)

# Monitoring and debugging
make logs              # All service logs
make logs-backend      # Backend logs only
make logs-postgres     # Database logs
make health           # Comprehensive health check
```

### Service-Specific Logging

```bash
# View logs for specific services
make logs-postgres
make logs-redis  
make logs-nats
make logs-mycelis-command
make logs-adminer
make logs-redis-commander

# Follow logs in real-time
docker compose logs -f mycelis-command --tail=100
```

## Configuration

### Environment Variables

#### Core Configuration
- `ENVIRONMENT`: `development`, `staging`, `production`
- `DEBUG`: Enable debug mode (development only)
- `SECRET_KEY`: JWT signing key (required, generate securely)
- `POSTGRES_PASSWORD`: Database password
- `ALLOWED_HOSTS`: CORS allowed origins

#### AI Configuration
- `AI_MODE`: `local`, `cloud`, `hybrid`
- `OLLAMA_URL`: Local Ollama instance URL
- `LOCAL_AI_URL`: LocalAI instance URL
- `OPENAI_API_KEY`: OpenAI API key (if using cloud models)

#### Security Configuration  
- `AIR_GAPPED`: Enable air-gapped mode (no external connections)
- `ENCRYPTION_KEY`: Data encryption key
- `AUDIT_LEVEL`: Audit logging level (`basic`, `detailed`, `comprehensive`)

### AI Model Configuration

#### Backend Connections Management

MYCELIS supports multiple AI backend providers with intelligent health monitoring:

**Supported Providers:**
- **Ollama**: Local model hosting with automatic model detection
- **vLLM**: High-performance inference server for large models
- **LM Studio**: Local AI development environment
- **External APIs**: OpenAI, Anthropic, etc.

**Three-Tier Health Check System:**
1. **Connectivity**: Service endpoint accessibility
2. **Availability**: Model catalog and readiness
3. **Functionality**: Actual inference capability

```bash
# Configure via UI: Settings → Backend Connections
# Or via API:
curl -X POST http://localhost:8000/api/v1/backend-connections \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Local Ollama",
    "connection_type": "ollama",
    "host": "localhost",
    "port": 11434,
    "description": "Local Ollama instance"
  }'
```

#### Local Models (Ollama)
```bash
# Install Ollama models
ollama pull llama3.1:latest
ollama pull llama3.1:8b
ollama pull codellama:latest
```

#### Cloud Models
Configure API keys in environment:
```bash
OPENAI_API_KEY=sk-your-key-here
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

## Agent Personas Management

### Core Concepts

- **Agent Persona**: AI agent definition with system prompt, tools, and model config
- **Tool Definitions**: Available capabilities that personas can use
- **Agent Runtime**: Execution engine that brings personas to life
- **Execution Tracking**: Performance metrics and audit trails

### Managing Personas

#### Via API

```bash
# List all personas
curl http://localhost:9000/api/v1/agent-personas

# Create new persona
curl -X POST http://localhost:9000/api/v1/agent-personas \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Financial Analyst",
    "system_prompt": "You are a world-class financial analyst...",
    "allowed_tools": ["internet_search", "financial_data"],
    "default_provider": "ollama",
    "default_model": "llama3.1:latest"
  }'

# Get persona performance metrics
curl http://localhost:9000/api/v1/agent-personas/{persona_id}/performance
```

#### Via Frontend UI
1. Navigate to Settings → Agent Personas
2. Create, edit, or delete personas using the visual interface
3. View execution history and performance metrics
4. Test personas with sample tasks

## Security

### Air-Gapped Deployment

For maximum security, deploy MYCELIS in air-gapped mode:

```bash
# Set air-gapped configuration
export AIR_GAPPED=true
export AI_MODE=local

# Start with local-only services
make up
```

### Security Features

- **Local-First AI**: All processing can occur without internet access
- **Data Encryption**: At-rest and in-transit encryption
- **Audit Logging**: Comprehensive activity tracking
- **RBAC**: Role-based access control
- **Secrets Management**: Environment-based configuration
- **Container Security**: Non-root users, minimal attack surface

## Monitoring & Operations

### Health Monitoring

```bash
# Comprehensive health check
make health

# Check individual components
curl http://localhost:9000/api/v1/healthz
curl http://localhost:9000/api/v1/readyz
curl http://localhost:8222/healthz  # NATS
```

### Performance Monitoring

- **Application Metrics**: Available at `/metrics` endpoint
- **Database Performance**: Monitor via Adminer or direct PostgreSQL queries
- **Message Queue**: NATS monitoring at http://localhost:8222
- **AI Model Performance**: Token usage, response times in execution logs

### Backup & Recovery

```bash
# Backup database
docker exec mycelis-postgres pg_dump -U mycelis mycelis > backup.sql

# Backup volumes
docker run --rm -v mycelis_postgres_data:/data -v $(pwd):/backup alpine \
  tar czf /backup/postgres_backup.tar.gz /data

# Restore database
docker exec -i mycelis-postgres psql -U mycelis mycelis < backup.sql
```

## Troubleshooting

### Common Issues

#### Service Won't Start
```bash
# Check service status
make status

# View service logs
make logs-[service-name]

# Restart specific service
docker compose restart [service-name]
```

#### Database Connection Issues
```bash
# Check database health
make logs-postgres

# Test connection
make db-shell

# Reset database (if needed)
make db-reset
```

#### AI Model Issues
```bash
# Check Ollama connectivity (local mode)
curl http://localhost:11434/api/version

# View AI provider logs
make logs-backend | grep "ai_provider"

# Test AI endpoint directly
curl -X POST http://localhost:9000/api/v1/ai/test
```

### Performance Issues

#### High Memory Usage
```bash
# Check container resource usage
docker stats

# Adjust container limits in docker-compose.yml
# Restart with new limits
make restart
```

#### Slow AI Responses
```bash
# Check AI model performance metrics
curl http://localhost:9000/api/v1/agent-personas/{id}/performance

# Monitor model inference times
make logs-backend | grep "ai_response_time"
```

## Contributing

### Development Workflow

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Follow the 250-line rule for all code files
4. Write tests for new functionality
5. Ensure all tests pass (`make test`)
6. Run code quality checks (`make lint`)
7. Commit changes (`git commit -m 'Add amazing feature'`)
8. Push to branch (`git push origin feature/amazing-feature`)
9. Create Pull Request

### Code Standards

- **Line Limit**: Maximum 250 lines per file (enforced)
- **Testing**: Minimum 80% test coverage
- **Type Safety**: Full TypeScript/Python type annotations
- **Documentation**: Comprehensive docstrings and comments
- **Security**: Security-first mindset, no hardcoded secrets

## License

Proprietary software. All rights reserved.

## Support

- **Documentation**: [docs.makeintellex.com/mycelis](https://docs.makeintellex.com/mycelis)
- **Issues**: GitHub Issues
- **Enterprise Support**: support@makeintellex.com

---

**Built with ❤️ by MakeIntellex**