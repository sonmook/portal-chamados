# syntax=docker/dockerfile:1
FROM python:3.12-slim-bookworm AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
# Cliente da mesma versão principal do servidor de testes. O certificado
# adicional permanece no secret do build e não é copiado para a imagem.
RUN --mount=type=secret,id=proxy_ca,mode=0444 \
    set -eu; \
    if [ -s /run/secrets/proxy_ca ]; then \
      export CURL_CA_BUNDLE=/run/secrets/proxy_ca; \
      export APT_CONFIG=/tmp/apt-ca.conf; \
      printf 'Acquire::https::CaInfo "/run/secrets/proxy_ca";\n' > "$APT_CONFIG"; \
    fi; \
    apt-get update; \
    apt-get install -y --no-install-recommends curl ca-certificates; \
    install -d /usr/share/postgresql-common/pgdg; \
    curl --fail --silent --show-error https://www.postgresql.org/media/keys/ACCC4CF8.asc \
      -o /usr/share/postgresql-common/pgdg/apt.postgresql.org.asc; \
    printf 'deb [signed-by=/usr/share/postgresql-common/pgdg/apt.postgresql.org.asc] https://apt.postgresql.org/pub/repos/apt bookworm-pgdg main\n' \
      > /etc/apt/sources.list.d/pgdg.list; \
    apt-get update; \
    apt-get install -y --no-install-recommends postgresql-client-18 git; \
    rm -rf /var/lib/apt/lists/* /tmp/apt-ca.conf
COPY requirements.txt requirements-postgres-test.txt ./
RUN --mount=type=secret,id=proxy_ca \
    if [ -s /run/secrets/proxy_ca ]; then export PIP_CERT=/run/secrets/proxy_ca; fi; \
    python -m pip install --no-cache-dir --require-hashes -r requirements-postgres-test.txt
COPY . ./
RUN sed -i 's/\r$//' deploy/postgres-teste/start.sh \
    && sh -n deploy/postgres-teste/start.sh \
    && groupadd --gid 10001 portal && useradd --uid 10001 --gid portal --no-create-home portal \
    && mkdir -p /data/private && chown -R portal:portal /app /data
USER portal
EXPOSE 8000
CMD ["sh", "deploy/postgres-teste/start.sh"]

# Ferramentas de navegador ficam somente no alvo opcional de homologação.
FROM base AS navegador
USER root
ENV PLAYWRIGHT_BROWSERS_PATH=/opt/nexaltri-playwright
RUN --mount=type=secret,id=proxy_ca,mode=0444 \
    set -eu; \
    if [ -s /run/secrets/proxy_ca ]; then \
      export PIP_CERT=/run/secrets/proxy_ca; \
      export NODE_EXTRA_CA_CERTS=/run/secrets/proxy_ca; \
      export APT_CONFIG=/tmp/apt-browser-ca.conf; \
      printf 'Acquire::https::CaInfo "/run/secrets/proxy_ca";\n' > "$APT_CONFIG"; \
    fi; \
    python -m pip install --no-cache-dir playwright==1.62.0; \
    python -m playwright install --with-deps chromium; \
    chmod -R a+rX /opt/nexaltri-playwright; \
    rm -rf /var/lib/apt/lists/* /tmp/apt-browser-ca.conf
USER portal
CMD ["python", "scripts/validar_fluxo_atendimento.py", "--postgresql"]

# O build padrão continua sem instalar Chromium.
FROM base AS app

