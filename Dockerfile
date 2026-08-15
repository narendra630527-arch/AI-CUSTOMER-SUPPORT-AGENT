FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy source files
COPY support_assistant /app/support_assistant
COPY app /app/app
COPY alembic /app/alembic
COPY alembic.ini /app/alembic.ini
COPY seed_db.py /app/seed_db.py
COPY demo.py /app/demo.py

ENV PYTHONPATH="/app"

EXPOSE 8000

# Run migrations, seed, and start uvicorn
CMD ["sh", "-c", "python -m alembic upgrade head && python seed_db.py && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
