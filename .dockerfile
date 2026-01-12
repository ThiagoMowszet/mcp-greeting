FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app
COPY . .

# Instalar dependencias usando uv
RUN uv sync --frozen

# Exponer el puerto
EXPOSE 8000

# Ejecutar el servidor
CMD ["uv", "run", "python", "main.py"]
