FROM python:3.11-slim

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

COPY pyproject.toml uv.lock README.md ./
COPY src ./src
COPY skills ./skills
COPY tests ./tests
COPY .env.example ./

RUN uv sync --frozen --no-dev

ENTRYPOINT ["uv", "run", "--no-sync", "parliament"]
CMD ["--help"]
