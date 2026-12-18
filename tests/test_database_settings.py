"""운영 설정 누락과 DB 연결 암호화·풀 제한을 검증해요."""
import os
import subprocess
import sys

import pytest
from sqlalchemy import create_engine

from backend.common.db_settings import engine_settings


def test_postgres_driver_ssl_and_pool():
    url, options = engine_settings('postgresql://test:password@localhost:6543/test', production=True)
    assert url.drivername == 'postgresql+psycopg'
    assert url.query['sslmode'] == 'require'
    assert options['connect_args']['prepare_threshold'] is None
    engine = create_engine(url, **options)
    try:
        assert engine.pool.size() == 1 and engine.pool._max_overflow == 0
        assert engine.dialect.name == 'postgresql'
    finally:
        engine.dispose()


@pytest.mark.parametrize('raw', ['sqlite:///:memory:', 'mysql://user:password@localhost/test'])
def test_production_rejects_non_postgres(raw):
    with pytest.raises(ValueError):
        engine_settings(raw, production=True)


@pytest.mark.parametrize('mode', ['disable', 'prefer', 'allow'])
def test_postgres_rejects_optional_ssl(mode):
    with pytest.raises(ValueError):
        engine_settings(f'postgresql://user:secret@localhost/test?sslmode={mode}')


def test_missing_production_database_fails_without_exposing_secret():
    result = subprocess.run([sys.executable, '-c', 'import backend.config'],
        env={**os.environ, 'APP_ENV': 'production', 'DATABASE_URL': ''}, capture_output=True, text=True)
    assert result.returncode != 0 and 'DATABASE_URL' in result.stderr


def test_sqlite_development_still_works():
    url, options = engine_settings('sqlite:///:memory:')
    engine = create_engine(url, **options)
    with engine.connect() as conn:
        assert conn.exec_driver_sql('SELECT 1').scalar_one() == 1
    engine.dispose()
