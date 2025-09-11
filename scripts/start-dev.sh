#!/bin/bash
# MYCELIS Platform Development Startup Script

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}MYCELIS Platform - Development Environment Startup${NC}"
echo "================================================="

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running. Please start Docker first.${NC}"
    exit 1
fi

# Check if Docker Compose is available
if ! command -v docker-compose > /dev/null 2>&1 && ! docker compose version > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker Compose is not available.${NC}"
    exit 1
fi

# Use docker compose if available, otherwise use docker-compose
COMPOSE_CMD="docker compose"
if ! docker compose version > /dev/null 2>&1; then
    COMPOSE_CMD="docker-compose"
fi

cd "$PROJECT_ROOT"

# Copy environment file if it doesn't exist
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env file from .env.development...${NC}"
    cp .env.development .env
fi

echo -e "${GREEN}Starting MYCELIS Platform services...${NC}"

# Build and start services
$COMPOSE_CMD --profile dev build --parallel
$COMPOSE_CMD --profile dev up -d

echo -e "${GREEN}Services started! Checking health...${NC}"

# Function to check service health
check_service() {
    local service_name=$1
    local max_attempts=30
    local attempt=1
    
    echo -n "Checking $service_name health: "
    
    while [ $attempt -le $max_attempts ]; do
        if $COMPOSE_CMD ps --format json | jq -r '.[] | select(.Service == "'$service_name'") | .Health' | grep -q "healthy"; then
            echo -e "${GREEN}✓ Healthy${NC}"
            return 0
        fi
        
        if [ $attempt -eq $max_attempts ]; then
            echo -e "${RED}✗ Unhealthy after $max_attempts attempts${NC}"
            return 1
        fi
        
        echo -n "."
        sleep 2
        ((attempt++))
    done
}

# Check each service
echo "Waiting for services to become healthy..."
sleep 5

check_service "postgres" || echo -e "${YELLOW}Warning: PostgreSQL may need more time${NC}"
check_service "redis" || echo -e "${YELLOW}Warning: Redis may need more time${NC}"  
check_service "nats" || echo -e "${YELLOW}Warning: NATS may need more time${NC}"
check_service "mycelis-command" || echo -e "${YELLOW}Warning: Backend may need more time${NC}"

echo ""
echo -e "${GREEN}MYCELIS Platform is starting up!${NC}"
echo "Services:"
echo "  📊 Backend API: http://localhost:8000"
echo "  📚 API Docs: http://localhost:8000/docs"
echo "  🗄️  Database Admin: http://localhost:8080 (adminer)"
echo "  🔴 Redis Commander: http://localhost:8081"
echo "  📊 NATS Monitoring: http://localhost:8222"
echo ""
echo "To view logs:"
echo "  All services: $COMPOSE_CMD logs -f"
echo "  Backend only: $COMPOSE_CMD logs -f mycelis-command"
echo "  Database only: $COMPOSE_CMD logs -f postgres"
echo ""
echo "To stop services:"
echo "  $COMPOSE_CMD down"
echo ""
echo -e "${GREEN}Happy coding! 🚀${NC}"