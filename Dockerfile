FROM astral/uv:python3.13-bookworm-slim

WORKDIR /app

# Copy project files
COPY pyproject.toml ./
# Resolve and install dependencies into a local .venv using Python 3.13
RUN uv sync --python 3.13

COPY . .

EXPOSE 8000

# Run FastAPI app
CMD ["uv", "run", "--python", "3.13", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]


