FROM python:3.12-slim

WORKDIR /app

# Dependências primeiro, para o Docker reaproveitar o cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY templates ./templates

# Não roda como root
RUN useradd --create-home appuser
USER appuser

EXPOSE 10000

# O Render define a variável PORT; o gunicorn precisa escutar em 0.0.0.0
CMD ["sh", "-c", "exec gunicorn -b 0.0.0.0:${PORT:-10000} --access-logfile - 'app:create_app()'"]
