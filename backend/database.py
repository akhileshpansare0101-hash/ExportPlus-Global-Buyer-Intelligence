import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_SQLITE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'exportplus.db')}"

# Supports SQLite locally by default, or MySQL via:
# DATABASE_URL=mysql+pymysql://user:password@localhost:3306/exportplus
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_SQLITE_URL)

engine_kwargs = {"pool_pre_ping": True}
if DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(DATABASE_URL, **engine_kwargs)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_database_info() -> dict:
    dialect = engine.dialect.name
    return {
        "dialect": dialect,
        "mode": "SQLite (local)" if dialect == "sqlite" else f"{dialect.upper()} (configured)",
        "mysql_compatible": True,
        "url_scheme": DATABASE_URL.split("://")[0],
    }
