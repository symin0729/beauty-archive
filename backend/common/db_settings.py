"""개발용 SQLite와 Supabase 연결 설정. 접속 주소를 오류에 포함하지 않아요."""

from sqlalchemy.engine import make_url


def engine_settings(raw_url: str, production: bool = False):
    """DB 주소를 정리하고 엔진 연결 설정을 돌려줘요."""
    try:
        url = make_url(raw_url)
    except Exception:
        raise ValueError("DB 주소 형식을 확인해 주세요. 실제 주소는 로그에 남기지 않아요.") from None
    if url.get_backend_name() == "sqlite":
        if production:
            raise ValueError("배포에서는 SQLite 대신 PostgreSQL을 설정해 주세요.")
        return url, {"connect_args": {"check_same_thread": False}}
    if url.drivername not in {"postgres", "postgresql", "postgresql+psycopg"}:
        raise ValueError("PostgreSQL(Psycopg 3) 또는 개발용 SQLite 주소를 사용해 주세요.")
    url = url.set(drivername="postgresql+psycopg")
    if not url.host or not url.username or not url.database:
        raise ValueError("PostgreSQL 주소에 호스트·사용자·DB 이름이 필요해요.")
    if url.query.get("sslmode", "require") not in {"require", "verify-ca", "verify-full"}:
        raise ValueError("PostgreSQL 연결에는 sslmode=require 이상의 암호화가 필요해요.")
    url = url.update_query_dict({"sslmode": url.query.get("sslmode", "require")})
    return url, {
        "connect_args": {"prepare_threshold": None, "connect_timeout": 10},
        "pool_size": 1, "max_overflow": 0, "pool_timeout": 10,
        "pool_pre_ping": True, "hide_parameters": True,
    }
