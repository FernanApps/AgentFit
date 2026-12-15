FROM python:3.11.9-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl git nodejs npm \
    && rm -rf /var/lib/apt/lists/* \
    && npm install -g @opencode/cli@2.4.1 \
    && pip install --no-cache-dir pytest==9.2.0 \
    && useradd --home-dir /var/lib/agent --create-home --uid 1000 --shell /bin/bash agent \
    && mkdir -p /var/lib/agent/.config/opencode /var/lib/agent/.local/share/opencode /var/lib/agent/.local/state /var/lib/agent/.cache \
    && chown -R agent:agent /var/lib/agent

USER agent
WORKDIR /workspace
