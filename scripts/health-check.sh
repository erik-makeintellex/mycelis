#!/bin/bash
# MYCELIS Platform Health Check Script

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

echo -e "${BLUE}MYCELIS Platform - Health Check${NC}"
echo "================================"

cd "$PROJECT_ROOT"

# Use docker compose if available, otherwise use docker-compose
COMPOSE_CMD="docker compose"
if ! docker compose version > /dev/null 2>&1; then
    COMPOSE_CMD="docker-compose"
fi

# Check if containers are running
echo -e "${YELLOW}Checking container status...${NC}"
$COMPOSE_CMD ps

echo ""
echo -e "${YELLOW}Performing health checks...${NC}"

# Function to check HTTP endpoint
check_http() {
    local url=$1
    local service_name=$2
    local expected_code=${3:-200}
    
    echo -n "  $service_name ($url): "
    
    if curl -f -s -o /dev/null -w "%{http_code}" "$url" | grep -q "$expected_code"; then
        echo -e "${GREEN}✓ OK${NC}"
        return 0
    else
        echo -e "${RED}✗ Failed${NC}"
        return 1
    fi
}

# Function to check TCP port
check_tcp() {
    local host=$1
    local port=$2
    local service_name=$3
    
    echo -n "  $service_name ($host:$port): "
    
    if timeout 5 bash -c "</dev/tcp/$host/$port" 2>/dev/null; then
        echo -e "${GREEN}✓ OK${NC}"
        return 0
    else
        echo -e "${RED}✗ Failed${NC}"
        return 1
    fi
}

# Function to check database
check_database() {
    echo -n "  PostgreSQL Database: "
    
    if $COMPOSE_CMD exec -T postgres pg_isready -U mycelis -d mycelis > /dev/null 2>&1; then
        echo -e "${GREEN}✓ OK${NC}"
        
        # Test database query
        echo -n "  Database Query Test: "
        if $COMPOSE_CMD exec -T postgres psql -U mycelis -d mycelis -c "SELECT 1;" > /dev/null 2>&1; then
            echo -e "${GREEN}✓ OK${NC}"
            return 0
        else
            echo -e "${RED}✗ Query Failed${NC}"
            return 1
        fi
    else
        echo -e "${RED}✗ Not Ready${NC}"
        return 1
    fi
}

# Function to check Redis
check_redis() {
    echo -n "  Redis Cache: "
    
    if $COMPOSE_CMD exec -T redis redis-cli ping | grep -q "PONG"; then
        echo -e "${GREEN}✓ OK${NC}"
        
        # Test Redis operations
        echo -n "  Redis Operations Test: "
        if $COMPOSE_CMD exec -T redis redis-cli set health_check_test "ok" > /dev/null 2>&1 && \
           $COMPOSE_CMD exec -T redis redis-cli get health_check_test | grep -q "ok" && \
           $COMPOSE_CMD exec -T redis redis-cli del health_check_test > /dev/null 2>&1; then
            echo -e "${GREEN}✓ OK${NC}"
            return 0
        else
            echo -e "${RED}✗ Operations Failed${NC}"
            return 1
        fi
    else
        echo -e "${RED}✗ Not Responding${NC}"
        return 1
    fi
}

# Function to check NATS
check_nats() {
    echo -n "  NATS JetStream: "
    
    if curl -f -s http://localhost:8222/healthz | grep -q "ok"; then
        echo -e "${GREEN}✓ OK${NC}"
        
        # Check JetStream info
        echo -n "  JetStream Info: "
        if curl -f -s http://localhost:8222/jsz | jq -r '.config.store_dir' | grep -q "/data/jetstream"; then
            echo -e "${GREEN}✓ OK${NC}"
            return 0
        else
            echo -e "${YELLOW}✓ Basic OK${NC}"
            return 0
        fi
    else
        echo -e "${RED}✗ Not Responding${NC}"
        return 1
    fi
}

# Function to check backend API
check_backend_api() {
    echo -n "  Backend API Health: "
    
    local max_attempts=10
    local attempt=1
    
    while [ $attempt -le $max_attempts ]; do
        if curl -f -s http://localhost:8000/api/v1/health/healthz | grep -q "healthy\|ok"; then
            echo -e "${GREEN}✓ OK${NC}"
            
            # Check readiness endpoint
            echo -n "  Backend API Readiness: "
            if curl -f -s http://localhost:8000/api/v1/health/readyz | grep -q "ready\|ok"; then
                echo -e "${GREEN}✓ OK${NC}"
                return 0
            else
                echo -e "${YELLOW}✓ Healthy but not ready${NC}"
                return 0
            fi
        fi
        
        if [ $attempt -eq $max_attempts ]; then
            echo -e "${RED}✗ Not Responding after $max_attempts attempts${NC}"
            return 1
        fi
        
        sleep 2
        ((attempt++))
    done
}

# Perform all health checks
overall_status=0

echo "Infrastructure Services:"
check_database || overall_status=1
check_redis || overall_status=1
check_nats || overall_status=1

echo ""
echo "Application Services:"
check_backend_api || overall_status=1

echo ""
echo "Development Tools:"
check_http "http://localhost:8080" "Database Admin (Adminer)" || echo -e "  ${YELLOW}Optional service${NC}"
check_http "http://localhost:8081" "Redis Commander" || echo -e "  ${YELLOW}Optional service${NC}"

echo ""
echo -e "${YELLOW}Service Endpoints:${NC}"
echo "  Backend API: http://localhost:8000"
echo "  API Documentation: http://localhost:8000/docs"
echo "  Database Admin: http://localhost:8080"
echo "  Redis Commander: http://localhost:8081"
echo "  NATS Monitoring: http://localhost:8222"

echo ""
if [ $overall_status -eq 0 ]; then
    echo -e "${GREEN}✅ All critical services are healthy!${NC}"
    echo -e "${GREEN}MYCELIS Platform is ready for development.${NC}"
else
    echo -e "${RED}❌ Some services are not healthy.${NC}"
    echo -e "${YELLOW}Check the logs with: docker compose logs -f${NC}"
fi

exit $overall_status