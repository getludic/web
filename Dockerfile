FROM python:3.14-slim

# AWS Lambda Web Adapter: proxies Lambda invocations to the local HTTP server.
# No-op outside Lambda, so the same image runs locally and in Docker Compose.
# Stored in the repository, because public.ecr.aws limits anonymous downloads.
ARG TARGETARCH
COPY vendor/aws-lambda-adapter/${TARGETARCH}/lambda-adapter /opt/extensions/lambda-adapter

RUN apt-get update && \
    apt-get install -y git curl gcc && \
    rm -rf /var/lib/apt/lists/* && \
    pip install uv --no-cache-dir

WORKDIR /app

COPY pyproject.toml uv.lock .

# Install the locked dependency set, so the image runs exactly what was tested.
RUN mkdir web && \
    touch web/__init__.py && \
    touch README.md && \
    uv export --frozen --no-dev --no-emit-project --format requirements-txt > /tmp/requirements.txt && \
    uv pip install --system --no-deps -r /tmp/requirements.txt && \
    uv pip install --system --no-deps .

COPY web web
COPY static static

USER nobody

EXPOSE 8000

CMD ["uvicorn", "web.server:app", "--host", "0.0.0.0", "--port", "8000"]
