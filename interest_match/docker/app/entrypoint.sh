#!/bin/sh
set -e

echo "Waiting PostgreSQL..."

until /app/.venv/bin/python - <<'EOF'
import asyncpg
import asyncio
import os

async def main():
    conn = await asyncpg.connect(
        host=os.environ["DB_HOST"],
        port=int(os.environ["DB_PORT"]),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
    )
    await conn.close()

asyncio.run(main())
EOF
do
    echo "PostgreSQL is unavailable - sleeping"
    sleep 2
done

echo "Database ready."

if [ ! -e /app/interest_match ]; then
    ln -s /app /app/interest_match
fi

echo "Running migrations..."

cd /app

/app/.venv/bin/alembic upgrade head

echo "Starting FastAPI..."

exec /app/.venv/bin/uvicorn \
    src.main:app \
    --host 0.0.0.0 \
    --port 8000 \
    --reload