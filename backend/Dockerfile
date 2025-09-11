# Multi-stage Dockerfile for MYCELIS Backend
# Optimized for fast builds, security, and minimal runtime size

ARG PYTHON_VERSION=3.11

# ============================================================================
# Builder Stage: Install dependencies and build artifacts
# ============================================================================
FROM python:${PYTHON_VERSION}-slim as builder

# Build arguments
ARG BUILDPLATFORM
ARG TARGETPLATFORM

# Environment variables for build
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies for building
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Update pip to latest version
RUN pip install --upgrade pip

# Create build user (security best practice)
RUN groupadd --gid 1000 builduser && \
    useradd --uid 1000 --gid builduser --shell /bin/bash --create-home builduser

# Set up build directory and change ownership
WORKDIR /build
RUN chown builduser:builduser /build

# Copy all source files first
COPY . .
RUN chown -R builduser:builduser /build

# Switch to build user
USER builduser

# Create virtual environment and install dependencies
RUN python -m venv /build/.venv && \
    . /build/.venv/bin/activate && \
    pip install --upgrade pip && \
    pip install -e .

# ============================================================================
# Runtime Stage: Minimal production image
# ============================================================================
FROM python:${PYTHON_VERSION}-slim as runtime

# Runtime environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH="/app"

# Install runtime system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Create application user (non-root for security)
RUN groupadd --gid 1001 mycelis && \
    useradd --uid 1001 --gid mycelis --shell /bin/bash --create-home mycelis

# Create application directory
WORKDIR /app

# Copy application and requirements from builder
COPY --from=builder --chown=mycelis:mycelis /build/app /app/app
COPY --from=builder --chown=mycelis:mycelis /build/pyproject.toml /app/

# Install dependencies directly in runtime
RUN pip install -e .

# Create logs directory
RUN mkdir -p /app/logs && chown -R mycelis:mycelis /app/logs

# Switch to application user
USER mycelis

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/v1/health/healthz || exit 1

# Default command (use system python with installed packages)
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# ============================================================================
# Development Stage: Extended runtime for local development
# ============================================================================
FROM runtime as development

# Switch back to root for development tools installation
USER root

# Install development tools
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    vim \
    htop \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Install development Python packages
COPY --from=builder /build/pyproject.toml /app/
RUN . /app/.venv/bin/activate && \
    pip install -e ".[dev]"

# Create development directories
RUN mkdir -p /app/tests /app/docs && \
    chown -R mycelis:mycelis /app/tests /app/docs

# Switch back to application user
USER mycelis

# Development command with hot reload
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload", "--log-level", "debug"]

# ============================================================================
# Production Stage: Optimized for production deployment
# ============================================================================
FROM runtime as production

# Production-specific optimizations
ENV ENVIRONMENT=production \
    DEBUG=false \
    LOG_LEVEL=INFO

# Remove unnecessary files for production
USER root
RUN find /app -name "*.pyc" -delete && \
    find /app -name "__pycache__" -type d -exec rm -rf {} + || true

# Switch back to application user
USER mycelis

# Production command with multiple workers
CMD ["gunicorn", "app.main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000", "--access-logfile", "/dev/stdout", "--error-logfile", "/dev/stderr", "--log-level", "info", "--timeout", "120", "--keep-alive", "5"]

# ============================================================================
# Test Stage: For running tests in CI/CD
# ============================================================================
FROM development as test

# Copy test files
COPY --from=builder --chown=mycelis:mycelis /build/tests /app/tests

# Test environment variables
ENV ENVIRONMENT=test \
    DEBUG=true

# Test command
CMD ["pytest", "tests/", "-v", "--cov=app", "--cov-report=term-missing"]