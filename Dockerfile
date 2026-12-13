FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ALBASE_DB_PATH=/data/albase.db

WORKDIR /app
COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py database.py schemas.py ./albase/
COPY static ./albase/static
RUN mkdir -p /data
EXPOSE 8000
CMD ["uvicorn", "main:app", "--app-dir", "/app/albase", "--host", "0.0.0.0", "--port", "8000"]
