# Use Python 3.9 slim image
FROM python:3.9-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    wget \
    git \
    build-essential \
    libpq-dev \
    libffi-dev \
    libssl-dev \
    pkg-config \
    && rm -rf /var/lib/apt/lists/*

# Install TA-Lib
RUN cd /tmp && \
    wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz && \
    tar -xzf ta-lib-0.4.0-src.tar.gz && \
    cd ta-lib/ && \
    ./configure --prefix=/usr && \
    make && \
    make install && \
    cd / && \
    rm -rf /tmp/ta-lib*

# Create non-root user
RUN groupadd -r trex && useradd -r -g trex trex

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/data_storage/databases \
             /app/data_storage/cache \
             /app/data_storage/exports \
             /app/logs && \
    chown -R trex:trex /app

# Switch to non-root user
USER trex

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Expose port
EXPOSE 8000

# Default command
CMD ["python", "main.py"]

# Multi-stage build for production
FROM python:3.9-slim as production

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app

WORKDIR /app

# Install only runtime dependencies
RUN apt-get update && apt-get install -y \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy TA-Lib from build stage
COPY --from=0 /usr/lib/libta_lib* /usr/lib/
COPY --from=0 /usr/include/ta-lib/ /usr/include/ta-lib/

# Create non-root user
RUN groupadd -r trex && useradd -r -g trex trex

# Copy installed packages
COPY --from=0 /usr/local/lib/python3.9/site-packages /usr/local/lib/python3.9/site-packages
COPY --from=0 /usr/local/bin /usr/local/bin

# Copy application
COPY --chown=trex:trex . .

# Create directories
RUN mkdir -p /app/data_storage/databases \
             /app/data_storage/cache \
             /app/data_storage/exports \
             /app/logs

USER trex

EXPOSE 8000

CMD ["python", "main.py"]
