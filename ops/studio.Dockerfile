FROM python:3.12-slim-bookworm
COPY --from=ghcr.io/astral-sh/uv:0.11.16 /uv /bin/uv
WORKDIR /studio
ENV PATH=/studio/.venv/bin:$PATH PYTHONPATH=/studio/services/studio:/studio/renderer:/studio PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project && mkdir /studio-data /studio-cli-home && chown 1000:1000 /studio-data /studio-cli-home
COPY alembic.ini .
COPY services services
COPY db db
COPY contracts contracts
COPY renderer renderer
COPY examples examples
COPY ai ai
COPY ops/verify_run.py ops/
RUN apt-get update && apt-get install -y --no-install-recommends g++ libcairo2 ffmpeg fontconfig && rm -rf /var/lib/apt/lists/*
USER 1000:1000
