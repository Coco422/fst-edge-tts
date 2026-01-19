# ============================================
# Base stage - 基础环境
# ============================================
FROM python:3.12-slim AS base

# 设置环境变量
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app

# 安装系统依赖
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# 安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 设置工作目录
WORKDIR /app

# ============================================
# Dependencies stage - 安装依赖
# ============================================
FROM base AS dependencies

# 仅复制依赖配置文件（利用 Docker 缓存）
COPY pyproject.toml uv.lock* ./

# 使用 uv 安装依赖到虚拟环境
# 这一层只有在依赖变化时才会重新构建
RUN uv sync --frozen --no-dev

# ============================================
# Runtime stage - 运行应用
# ============================================
FROM base AS runtime

# 从 dependencies 阶段复制虚拟环境
COPY --from=dependencies /app/.venv /app/.venv

# 复制应用代码（这一层会在代码变化时重新构建）
COPY app /app

# 创建缓存目录
RUN mkdir -p /app/cache

# 设置环境变量，使用虚拟环境中的 Python
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH=/app

# 暴露端口
EXPOSE 8000

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health')" || exit 1

# 创建非 root 用户运行应用
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app && \
    chmod -R 755 /app

USER appuser

# 启动命令
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--app-dir", "/app"]
