import os
from dotenv import load_dotenv

load_dotenv()


class PostgresConfig:
    def __init__(self):
        self.host = os.getenv("POSTGRES_HOST", "postgres")
        self.port = int(os.getenv("POSTGRES_PORT", "5432"))
        self.database = os.getenv("POSTGRES_DB", "notebooklm")
        self.user = os.getenv("POSTGRES_USER", "notebooklm")
        self.password = os.getenv("POSTGRES_PASSWORD", "notebooklm_dev")
        self.sslmode = os.getenv("POSTGRES_SSLMODE", "disable")

    @property
    def connection_string(self) -> str:
        return (
            f"postgresql://{self.user}:{self.password}@"
            f"{self.host}:{self.port}/{self.database}"
            f"?sslmode={self.sslmode}&connect_timeout=10"
        )

    def validate(self) -> bool:
        return bool(self.password and self.host and self.user)

    def __repr__(self) -> str:
        return f"PostgresConfig(host={self.host}, port={self.port}, db={self.database})"


def get_postgres_config() -> PostgresConfig:
    config = PostgresConfig()
    if not config.validate():
        raise ValueError("Invalid PostgreSQL config")
    return config


def test_connection() -> bool:
    try:
        import psycopg
        config = get_postgres_config()
        conn = psycopg.connect(config.connection_string)
        conn.close()
        print(f"PostgreSQL OK: {config.host}")
        return True
    except ImportError:
        print("psycopg not installed")
        return False
    except Exception as e:
        print(f"PostgreSQL failed: {e}")
        return False
