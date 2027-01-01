# Build from the repository root: docker build -f infra/deploy/api.Dockerfile .
FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/apps/api/src
WORKDIR /app

# psql runs infra/synthetic/prepare_database.sql; openssl makes the database certificate.
RUN apt-get update && apt-get install -y --no-install-recommends postgresql-client openssl \
    && rm -rf /var/lib/apt/lists/*

COPY apps/api/requirements.lock apps/api/requirements.lock
RUN pip install --no-cache-dir --require-hashes --no-deps --only-binary :all: -r apps/api/requirements.lock \
    && useradd --uid 10001 --create-home app \
    && install -d -o app -g app -m 700 /seed

COPY apps/api/src apps/api/src
COPY scripts/dev scripts/dev
COPY infra/synthetic/prepare_database.sql infra/synthetic/
COPY infra/deploy/prepare.sh infra/deploy/certs.sh infra/deploy/

USER app
EXPOSE 8000
# The command of the DevOps handoff guide. The container publishes no port: only the web service reaches it.
CMD ["waitress-serve", "--listen=0.0.0.0:8000", "--threads=8", "--no-clear-untrusted-proxy-headers", \
     "globiq.config.wsgi:application"]
