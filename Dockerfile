FROM astral/uv:python3.13-bookworm-slim

WORKDIR /app

# 1) 安装 Ghostscript；2) 清理 apt 缓存以减小镜像体积
RUN set -eux; \
    apt-get update; \
    DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        ghostscript \
    ; \
    rm -rf /var/lib/apt/lists/*


# 仅复制依赖文件，充分利用构建缓存（如果你有 uv.lock 也一起复制）
COPY pyproject.toml uv.lock* ./

# 同步并安装 Python 依赖到本地 .venv（使用 uv，自带 Python 3.13）
RUN uv sync

# 复制项目源码
COPY . .

EXPOSE 8000

# 运行 FastAPI
CMD ["uv", "run", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
