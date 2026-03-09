FROM python:3.14-slim AS base

# Install basic system dependencies in smaller layers for better caching
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgeos-dev \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    libgdal-dev \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    libproj-dev \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

FROM base AS development

# Install development dependencies in smaller layers
RUN apt-get update && apt-get install -y --no-install-recommends \
    wget \
    procps \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    openssh-client \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs \
    npm \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update && apt-get install -y --no-install-recommends \
    binutils \
    bash \
    bash-completion \
    && rm -rf /var/lib/apt/lists/*

# Install cline with cleanup
RUN npm install -g cline && npm cache clean --force

ENV VIRTUAL_ENV="/app/.venv" \
    PATH="$VIRTUAL_ENV/bin:$PATH"

WORKDIR /app

FROM base AS python-dependencies

WORKDIR /app

# Copy requirements first for better Docker layer caching
COPY ./requirements.txt /app/requirements.txt

# Install Python dependencies with compression and cleanup
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt && \
    find /usr/local/lib/python3.14/site-packages -name '*.pyc' -delete && \
    find /usr/local/lib/python3.14/site-packages -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true

FROM base AS production

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DJANGO_SETTINGS_MODULE=sample_project.settings

# Copy installed Python packages from dependencies stage
COPY --from=python-dependencies /usr/local /usr/local

# Copy Django application files first
COPY . /app

# Copy entrypoint script and set permissions
COPY ./entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh && \
    chown root:root /app/entrypoint.sh

# Set working directory
WORKDIR /app

# Expose the port the app runs on
EXPOSE 8000

# Command to run the application
ENTRYPOINT ["/app/entrypoint.sh"]
