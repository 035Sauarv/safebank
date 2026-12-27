import os

import psycopg
import redis
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

redis_client = redis.Redis(
    host=os.getenv("REDIS_HOST", "127.0.0.1"), decode_responses=True
)


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "15432")),
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.getenv("GUARD_DB", "guard_db"),
        row_factory=dict_row,
    )
