FROM python:3.14-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY README.md ./
COPY src ./src
RUN uv sync --locked --no-dev

RUN useradd --create-home app
USER app

ENV PATH="/app/.venv/bin:$PATH"
# Development
# CMD ["uvicorn", "secret_sharer.main:app", "--host", "0.0.0.0", "--port", "8000"]
CMD ["sh", "-c", "exec uvicorn secret_sharer.main:app --host 0.0.0.0 --port ${PORT:-8000}"]