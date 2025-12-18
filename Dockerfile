# Multi-stage build for optimized Docker image
# Using Python 3.9.6 as specified - compatible with Django 3.0.4 and all dependencies

# Stage 1: Build dependencies
FROM python:3.9.6-slim as builder

# Set build environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_DEFAULT_TIMEOUT=100

# Install system dependencies for building Python packages
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    default-libmysqlclient-dev \
    pkg-config \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

# Create and set working directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt /app/

# Upgrade pip and install build tools
RUN pip install --upgrade pip==23.0.1 setuptools==57.5.0 wheel==0.44.0

# Install Python dependencies to a temporary location
# Using --no-deps for conflicting packages and installing them separately
RUN pip install --user --upgrade protobuf==5.29.2 && \
    pip install --user -r requirements.txt --no-deps || \
    pip install --user -r requirements.txt

# Stage 2: Runtime image
FROM python:3.9.6-slim

# Set runtime environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app \
    DJANGO_SETTINGS_MODULE=sensai.settings.production

# Install runtime system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    default-libmysqlclient-dev \
    curl \
    libffi7 \
    libssl1.1 \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user for security
RUN groupadd -r django && useradd -r -g django -u 1000 django

# Create necessary directories with proper permissions
RUN mkdir -p /app /var/log/uwsgi /app/media /app/static /app/logs /home/django/.local && \
    chown -R django:django /app /var/log/uwsgi /app/logs /home/django

# Set working directory
WORKDIR /app

# Copy Python packages from builder stage to user's local directory
COPY --from=builder --chown=django:django /root/.local /home/django/.local

# Add user's local bin to PATH
ENV PATH="/home/django/.local/bin:$PATH"

# Copy application code
COPY --chown=django:django . /app/

# Switch to non-root user
USER django

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:8000/admin/ || exit 1

# Default command (can be overridden)
CMD ["uwsgi", "--ini", "uwsgi.ini"]
