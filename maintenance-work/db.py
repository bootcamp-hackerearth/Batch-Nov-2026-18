"""SQLAlchemy engine, declarative Base, and session factory for Sprint 2."""

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

import config


class Base(DeclarativeBase):
    pass


def get_engine(database_url: str | None = None) -> Engine:
    url = database_url or config.DATABASE_URL
    if url == 'sqlite:///:memory:':
        engine = create_engine(url, connect_args={'check_same_thread': False}, poolclass=StaticPool, future=True)
    else:
        engine = create_engine(url, pool_pre_ping=True, pool_recycle=280, future=True)
    if url.startswith('sqlite'):
        @event.listens_for(engine, 'connect')
        def _enable_sqlite_fk(dbapi_conn, _record) -> None:
            cursor = dbapi_conn.cursor()
            cursor.execute('PRAGMA foreign_keys=ON')
            cursor.close()
    return engine


def get_session_factory(engine: Engine | None = None) -> sessionmaker[Session]:
    return sessionmaker(bind=engine or get_engine(), expire_on_commit=False)


def init_db(database_url: str | None = None) -> Engine:
    import db_models  # noqa: F401  # Register ORM tables on Base.metadata

    engine = get_engine(database_url)
    Base.metadata.create_all(engine)
    return engine

