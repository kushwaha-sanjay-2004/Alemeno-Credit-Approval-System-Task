#!/usr/bin/env bash
set -e

cd /app/backend

# Wait for DB to be ready (simple)
python - <<'PY'
import time,sys,os
import psycopg2
db_host=os.environ.get('DATABASE_HOST','db')
for _ in range(30):
    try:
        conn=psycopg2.connect(dbname=os.environ.get('DATABASE_NAME','creditdb'),
                              user=os.environ.get('DATABASE_USER','postgres'),
                              password=os.environ.get('DATABASE_PASSWORD','postgres'),
                              host=db_host)
        conn.close()
        print("DB ready")
        break
    except Exception as e:
        print("Waiting for DB...", e)
        time.sleep(2)
else:
    print("DB did not become ready - exiting")
    sys.exit(1)
PY

# Run Django command
exec "$@"
