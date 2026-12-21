
# Stage 1: Builder
FROM python:3.12-slim AS builder

WORKDIR /build

ENV VIRTUAL_ENV=/opt/venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"

RUN python -m venv $VIRTUAL_ENV

COPY requirements.txt .

# Upgrade pip and setuptools, then install dependencies
RUN pip install --no-cache-dir --default-timeout=120 --retries=5 --upgrade pip setuptools && \
    pip install --no-cache-dir --default-timeout=120 --retries=5 -r requirements.txt


# Stage 2: Runtime
FROM python:3.12-slim AS runtime

WORKDIR /app

# Update Debian OS packages
RUN apt-get update && \
    apt-get upgrade -y && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

# Remove unused system pip
RUN rm -rf /usr/local/lib/python3.12/site-packages/pip \
    /usr/local/lib/python3.12/site-packages/pip-*.dist-info \
    /usr/local/bin/pip \
    /usr/local/bin/pip3 \
    /usr/local/bin/pip3.12

ENV VIRTUAL_ENV=/opt/venv
ENV PATH="$VIRTUAL_ENV/bin:$PATH"
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy updated virtual environment from builder
COPY --from=builder /opt/venv /opt/venv

# Remove outdated bundled pip SBOM containing stale setuptools metadata
RUN rm -f /opt/venv/lib/python3.12/site-packages/pip/_vendor/bom.cdx.json

# Copy application source
COPY app/ ./app/
COPY alembic.ini ./
COPY migrations/ ./migrations/

# Create non-root user
RUN useradd --create-home --uid 10001 appuser && \
    chown -R appuser:appuser /app

USER appuser

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
