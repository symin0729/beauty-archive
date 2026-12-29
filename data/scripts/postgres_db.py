"""Supabase용 테이블 생성·seed 갱신·검사. 관리: M

MIGRATION_DATABASE_URL(Session pooler)만 사용해요. 앱 시작 시 호출하지 않아요.
init은 빈 앱 스키마만 허용하고 refresh는 사용자 표를 건드리지 않아요.
"""
from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from backend.common.env import load_environment
from sqlalchemy import Boolean, Integer, MetaData, create_engine, inspect, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.pool import NullPool

import check_seed
from backend.common.db_settings import engine_settings

SEED_FILES = [
    ('sources.csv', 'evidence_source'), ('products.csv', 'product'),
    ('ingredients.csv', 'ingredient'), ('product_ingredients.csv', 'product_ingredient'),
    ('functions.csv', 'function'), ('functional_claims.csv', 'functional_cosmetics_claim'),
    ('ingredient_functions.csv', 'ingredient_function'), ('product_general_tags.csv', 'product_general_tag'),
    ('allergens.csv', 'allergen'), ('product_allergens.csv', 'product_allergen'),
    ('ingredient_oil_types.csv', 'ingredient_oil_type'), ('product_oil_ingredients.csv', 'product_oil_ingredient'),
    ('profile_options.csv', 'profile_option'),
]
USER_TABLES = ('app_user', 'user_profile', 'user_vanity_product', 'user_routine_item', 'analysis_run', 'comparison_run', 'product_registration_request', 'daily_skin_notes', 'product_usage_log')
# 번호를 다른 사용자 표에서 참조하거나 사전의 기준이 되는 표는 지우지 않아요.
LOG_TABLES = ('chat_guard_log', 'chat_route_log')
COUNTER_TABLES = ('chat_usage_counter',)  # 이브 사용량 세기 (planning/10 §5.4)  # 개인정보 없는 운영 기록 (planning/10 §8.4)
PARENT_TABLES = {'evidence_source', 'product', 'ingredient', 'function', 'allergen', 'ingredient_oil_type', 'profile_option'}
ALL_TABLES = {table for _, table in SEED_FILES} | set(USER_TABLES) | set(LOG_TABLES) | set(COUNTER_TABLES)
SCHEMA = ROOT / 'backend/common/schema_postgres.sql'


class PreparationError(Exception):
    """비밀 값을 포함하지 않는 작업 안내."""


def read_catalog(seed_dir: Path, metadata: MetaData) -> dict[str, list[dict]]:
    """검사된 CSV를 PostgreSQL 자료형으로 변환해요. 원본 CSV는 수정하지 않아요."""
    missing = [name for name, _ in SEED_FILES if not (seed_dir / name).is_file()]
    if missing:
        raise PreparationError('필수 seed 파일이 없어요: ' + ', '.join(missing))
    report = check_seed.check(seed_dir)
    if not report.ok:
        # 검사 결과에 원본 자료가 포함될 수 있어 상세 출력은 별도 검사 명령에서 확인해요.
        raise PreparationError(f'seed 검사 오류 {report.error_count()}개예요. check_seed.py로 확인해 주세요.')
    result = {}
    for name, table_name in SEED_FILES:
        table = metadata.tables[table_name]
        rows = []
        with (seed_dir / name).open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            header = {key.strip() for key in reader.fieldnames or []}
            columns = [col for col in table.columns if col.name in header]
            if not columns or not {col.name for col in table.primary_key}.issubset(header):
                raise PreparationError(f'{name}: 기본 키와 열 이름을 확인해 주세요.')
            for number, raw in enumerate(reader, 2):
                raw = {(key or '').strip(): (value or '').strip() for key, value in raw.items()}
                values = {}
                for col in columns:
                    value = raw[col.name]
                    if value == '':
                        values[col.name] = None
                    elif isinstance(col.type, Boolean):
                        if value.lower() not in {'true', 'false', '1', '0', 'yes', 'no', 'y', 'n', '참', '거짓'}:
                            raise PreparationError(f'{name} {number}번째 줄: 참/거짓 값을 확인해 주세요.')
                        values[col.name] = value.lower() in {'true', '1', 'yes', 'y', '참'}
                    elif isinstance(col.type, Integer):
                        try:
                            values[col.name] = int(value)
                        except ValueError:
                            raise PreparationError(f'{name} {number}번째 줄: 숫자 값을 확인해 주세요.') from None
                    else:
                        values[col.name] = value
                rows.append(values)
        result[table_name] = rows
    return result


def initialize(conn):
    """기존 앱 테이블이 하나라도 있으면 초기 생성을 중단해요."""
    if ALL_TABLES & set(inspect(conn).get_table_names(schema='public')):
        raise PreparationError('앱 테이블이 이미 있어요. init을 반복하지 말고 refresh 또는 check를 사용해 주세요.')
    for statement in SCHEMA.read_text().split(';'):
        if statement.strip():
            conn.execute(text(statement))
    # Supabase 기본 API 역할에 앱 자료가 노출되지 않게 명시적으로 회수해요.
    roles = set(conn.execute(text('SELECT rolname FROM pg_roles')).scalars())
    for table in sorted(ALL_TABLES):
        conn.execute(text(f'REVOKE ALL ON TABLE public."{table}" FROM PUBLIC'))
        for role in ('anon', 'authenticated', 'service_role'):
            if role in roles:
                conn.execute(text(f'REVOKE ALL ON TABLE public."{table}" FROM "{role}"'))


def write_catalog(conn, metadata, catalog, refresh=False):
    """전체 트랜잭션에서 사전은 upsert, 연결표는 교체해요. 사용자 표는 보존해요."""
    if refresh:
        # 사전 번호를 삭제하거나 바꾸는 갱신은 자동 수행하지 않아요.
        for table_name in sorted(PARENT_TABLES):
            table = metadata.tables[table_name]
            keys = list(table.primary_key.columns)
            incoming = {tuple(row[col.name] for col in keys) for row in catalog[table_name]}
            existing = set(map(tuple, conn.execute(table.select().with_only_columns(*keys)).all()))
            if existing - incoming:
                raise PreparationError(f'{table_name}: 기존 번호가 seed에서 빠졌어요. 번호 삭제·재사용 여부를 먼저 검토해 주세요.')
        products = metadata.tables['product']
        current = dict(conn.execute(products.select().with_only_columns(products.c.product_id, products.c.goods_no)).all())
        if any(row['product_id'] in current and current[row['product_id']] != row['goods_no'] for row in catalog['product']):
            raise PreparationError('product: 기존 제품 번호와 goods_no 연결을 바꿀 수 없어요. 번호 재사용 여부를 확인해 주세요.')
        for _, table_name in reversed(SEED_FILES):
            if table_name not in PARENT_TABLES:
                conn.execute(metadata.tables[table_name].delete())
    for _, table_name in SEED_FILES:
        table = metadata.tables[table_name]
        rows = catalog[table_name]
        stmt = insert(table)
        if refresh and table_name in PARENT_TABLES:
            columns = [col.name for col in table.primary_key]
            updates = {col.name: stmt.excluded[col.name] for col in table.columns if col.name not in columns}
            stmt = stmt.on_conflict_do_update(index_elements=columns, set_=updates)
        for offset in range(0, len(rows), 500):
            conn.execute(stmt, rows[offset:offset + 500])


MIGRATIONS = {
    # 12-19: 이미 init한 배포 DB에 새 표만 더해요. 기존 표·자료는 건드리지 않아요.
    'chat_guard_log': [
        """CREATE TABLE IF NOT EXISTS chat_guard_log (
            log_id INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY, created_at TEXT NOT NULL,
            intent TEXT, answer_class TEXT NOT NULL, model TEXT, variant TEXT, violations TEXT NOT NULL,
            data_version TEXT NOT NULL, rule_version TEXT NOT NULL)""",
        'CREATE INDEX IF NOT EXISTS idx_chat_guard_log_created ON chat_guard_log(created_at)',
    ],
    'chat_route_log': [  # 12-21: 이브 처리 단계 기록 (질문 원문·사용자 번호 없음)
        """CREATE TABLE IF NOT EXISTS chat_route_log (
            log_id INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY, created_at TEXT NOT NULL,
            stage TEXT NOT NULL, tool TEXT, intent TEXT, answer_class TEXT NOT NULL, mode TEXT NOT NULL,
            page TEXT, resumed INTEGER NOT NULL DEFAULT 0, latency_ms INTEGER NOT NULL)""",
        'CREATE INDEX IF NOT EXISTS idx_chat_route_log_created ON chat_route_log(created_at)',
    ],
    'chat_usage_counter': [
        'CREATE TABLE IF NOT EXISTS chat_usage_counter (bucket TEXT PRIMARY KEY, calls INTEGER NOT NULL, expires_at TEXT NOT NULL)',
        'CREATE INDEX IF NOT EXISTS idx_chat_usage_counter_expires ON chat_usage_counter(expires_at)',
    ],
    'product_registration_request': [
        """CREATE TABLE IF NOT EXISTS product_registration_request (
            request_id INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
            brand TEXT NOT NULL,
            product_name TEXT NOT NULL,
            category TEXT NOT NULL CHECK (category IN ('cleanser', 'toner', 'ampoule', 'lotion/cream', 'suncare')),
            product_url TEXT,
            comment TEXT,
            status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'reviewed', 'registered', 'rejected')),
            created_at TEXT NOT NULL)""",
        'CREATE INDEX IF NOT EXISTS idx_product_registration_request_user ON product_registration_request(user_id, created_at)',
    ],
    'daily_skin_notes': [  # 12-28: H 뷰티 다이어리 스킨 노트
        """CREATE TABLE IF NOT EXISTS daily_skin_notes (
            id INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
            record_date TEXT NOT NULL,
            skin_conditions TEXT NOT NULL DEFAULT '[]',
            morning_routine_completed BOOLEAN NOT NULL DEFAULT FALSE,
            evening_routine_completed BOOLEAN NOT NULL DEFAULT FALSE,
            selected_product_ids TEXT NOT NULL DEFAULT '[]',
            memo TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            CONSTRAINT uq_daily_skin_notes_user_date UNIQUE (user_id, record_date))""",
        'CREATE INDEX IF NOT EXISTS idx_daily_skin_notes_user_date ON daily_skin_notes(user_id, record_date DESC)',
    ],
    'product_usage_log': [  # 12-29: v2 V1 제품별 사용 기록 쌓기
        """CREATE TABLE IF NOT EXISTS product_usage_log (
            log_id INTEGER GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
            product_id INTEGER NOT NULL REFERENCES product(product_id),
            rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
            repurchase_intent TEXT NOT NULL CHECK(repurchase_intent IN ('yes', 'maybe', 'no')),
            feel_tags TEXT NOT NULL DEFAULT '[]',
            recorded_date TEXT NOT NULL,
            season TEXT NOT NULL CHECK(season IN ('spring', 'summer', 'fall', 'autumn', 'winter')),
            memo TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL)""",
        'CREATE INDEX IF NOT EXISTS idx_product_usage_log_user_product ON product_usage_log(user_id, product_id, recorded_date DESC)',
        'CREATE INDEX IF NOT EXISTS idx_product_usage_log_user_date ON product_usage_log(user_id, recorded_date DESC)',
    ],
}


def migrate(conn):
    """없는 새 표만 만들고, 기존 표 변경 및 기본 API 역할 권한을 회수해요. 여러 번 실행해도 같아요."""
    roles = set(conn.execute(text('SELECT rolname FROM pg_roles')).scalars())
    # 기존 사용자 표 컬럼 보완 (IF NOT EXISTS)
    conn.execute(text('ALTER TABLE public.app_user ADD COLUMN IF NOT EXISTS skin_condition_agreed INTEGER NOT NULL DEFAULT 0'))
    conn.execute(text('ALTER TABLE public.app_user ADD COLUMN IF NOT EXISTS skin_condition_agreed_at TEXT'))
    conn.execute(text('ALTER TABLE public.user_vanity_product ADD COLUMN IF NOT EXISTS is_stored INTEGER DEFAULT 0'))
    conn.execute(text('ALTER TABLE public.user_vanity_product ADD COLUMN IF NOT EXISTS is_finished INTEGER NOT NULL DEFAULT 0'))
    conn.execute(text('ALTER TABLE public.user_vanity_product ADD COLUMN IF NOT EXISTS finished_at TEXT'))
    # daily_skin_notes 초기 초안 컬럼명 하위 호환성 (morning_routine_done -> morning_routine_completed 등)
    conn.execute(text("""
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='public' AND table_name='daily_skin_notes' AND column_name='morning_routine_done') THEN
                ALTER TABLE public.daily_skin_notes RENAME COLUMN morning_routine_done TO morning_routine_completed;
            END IF;
            IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='public' AND table_name='daily_skin_notes' AND column_name='night_routine_done') THEN
                ALTER TABLE public.daily_skin_notes RENAME COLUMN night_routine_done TO evening_routine_completed;
            END IF;
            IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='public' AND table_name='daily_skin_notes' AND column_name='used_product_ids') THEN
                ALTER TABLE public.daily_skin_notes RENAME COLUMN used_product_ids TO selected_product_ids;
            END IF;
            IF EXISTS (SELECT 1 FROM information_schema.columns WHERE table_schema='public' AND table_name='daily_skin_notes' AND column_name='note') THEN
                ALTER TABLE public.daily_skin_notes RENAME COLUMN note TO memo;
            END IF;
        END $$;
    """))
    # 성능 최적화: 검색 및 대체상품 탐색용 인덱스 보강 (IF NOT EXISTS)
    conn.execute(text('CREATE INDEX IF NOT EXISTS idx_ingredient_standard_name ON public.ingredient(standard_name)'))
    conn.execute(text('CREATE INDEX IF NOT EXISTS idx_product_ingredient_raw_name ON public.product_ingredient(raw_ingredient_name)'))
    conn.execute(text('CREATE INDEX IF NOT EXISTS idx_functional_claim_category ON public.functional_cosmetics_claim(functional_category_id, verification_status)'))
    for table, statements in MIGRATIONS.items():
        for statement in statements:
            conn.execute(text(statement))
        conn.execute(text(f'REVOKE ALL ON TABLE public."{table}" FROM PUBLIC'))
        for role in ('anon', 'authenticated', 'service_role'):
            if role in roles:
                conn.execute(text(f'REVOKE ALL ON TABLE public."{table}" FROM "{role}"'))


def check_database(conn) -> dict[str, int]:
    existing = set(inspect(conn).get_table_names(schema='public'))
    if ALL_TABLES - existing:
        raise PreparationError('필요한 앱 테이블이 없어요. 먼저 init을 준비해 주세요.')
    return {name: conn.execute(text(f'SELECT count(*) FROM public."{name}"')).scalar_one()
            for name in sorted(ALL_TABLES)}


def grant_runtime(conn, role: str):
    """이미 만든 전용 로그인 역할에 필요한 앱 권한만 부여해요."""
    import re
    if not re.fullmatch(r'[a-z][a-z0-9_]{0,62}', role) or role in {'postgres', 'anon', 'authenticated', 'service_role'}:
        raise PreparationError('전용 런타임 역할 이름을 확인해 주세요.')
    row = conn.execute(text('SELECT rolcanlogin, rolsuper, rolbypassrls FROM pg_roles WHERE rolname=:role'), {'role': role}).first()
    if not row or not row[0] or row[1] or row[2]:
        raise PreparationError('일반 LOGIN 역할을 먼저 준비해 주세요. 관리자·BYPASSRLS 역할은 사용하지 않아요.')
    # 역할은 새 전용 역할로 만들고 다른 역할 멤버십을 부여하지 않아요.
    if conn.execute(text('SELECT 1 FROM pg_auth_members m JOIN pg_roles r ON r.oid=m.member WHERE r.rolname=:role'), {'role': role}).first():
        raise PreparationError('런타임 역할에 다른 역할 멤버십이 있어요. 전용 역할을 검토해 주세요.')
    conn.execute(text(f'GRANT USAGE ON SCHEMA public TO "{role}"'))
    for _, table in SEED_FILES:
        conn.execute(text(f'GRANT SELECT ON TABLE public."{table}" TO "{role}"'))
    for table in USER_TABLES:
        conn.execute(text(f'GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE public."{table}" TO "{role}"'))
    for table in LOG_TABLES:
        conn.execute(text(f'GRANT SELECT, INSERT ON TABLE public."{table}" TO "{role}"'))
    for table in COUNTER_TABLES:
        conn.execute(text(f'GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE public."{table}" TO "{role}"'))
    for table, column in (('app_user', 'user_id'), ('analysis_run', 'analysis_id'), ('comparison_run', 'comparison_id'),
                          ('chat_guard_log', 'log_id'), ('chat_route_log', 'log_id'), ('product_registration_request', 'request_id'),
                          ('daily_skin_notes', 'id'), ('product_usage_log', 'log_id')):
        sequence = conn.execute(text('SELECT pg_get_serial_sequence(:table, :column)'), {'table': f'public.{table}', 'column': column}).scalar_one()
        conn.execute(text(f'GRANT USAGE ON SEQUENCE {sequence} TO "{role}"'))


def run(engine, action, seed_dir, runtime_role=None):
    with engine.begin() as conn:
        # 다른 적재 작업과 겹치지 않게 하고 전체 작업을 한 번에 저장해요.
        conn.execute(text("SET LOCAL search_path TO public"))
        conn.execute(text("SET LOCAL lock_timeout = '10s'"))
        conn.execute(text('SELECT pg_advisory_xact_lock(72831941)'))
        if action == 'init':
            initialize(conn)
        if action == 'migrate':
            migrate(conn)
        if action in {'init', 'refresh'}:
            check_database(conn)
            names = ', '.join(f'public."{name}"' for name in sorted(ALL_TABLES))
            conn.execute(text(f'LOCK TABLE {names} IN SHARE ROW EXCLUSIVE MODE'))
            metadata = MetaData()
            metadata.reflect(bind=conn, schema=None, only=sorted(ALL_TABLES))
            catalog = read_catalog(seed_dir, metadata)
            write_catalog(conn, metadata, catalog, refresh=action == 'refresh')
        if action == 'grant-runtime':
            check_database(conn)
            grant_runtime(conn, runtime_role or '')
        counts = check_database(conn)
        size = conn.execute(text('SELECT pg_database_size(current_database())')).scalar_one()
    return counts, size


def main():
    parser = argparse.ArgumentParser(description='Supabase 앱 테이블·seed 준비(기존 사용자 데이터 보존)')
    parser.add_argument('action', choices=('init', 'migrate', 'refresh', 'check', 'grant-runtime'))
    parser.add_argument('--seed-dir', type=Path, default=ROOT / 'data/seed')
    parser.add_argument('--runtime-role')
    args = parser.parse_args()
    load_environment(ROOT)
    raw_url = os.getenv('MIGRATION_DATABASE_URL', '').strip()
    if not raw_url:
        print('❌ 로컬 비밀 설정에 MIGRATION_DATABASE_URL(Session pooler)을 넣어 주세요.')
        return 1
    engine = None
    try:
        url, options = engine_settings(raw_url)
        if url.get_backend_name() != 'postgresql' or url.port == 6543:
            raise PreparationError('적재에는 PostgreSQL Session pooler 주소(일반적으로 5432)를 사용해 주세요.')
        # 적재 작업은 연결 하나만 사용하고 종료 시 반환해요.
        options = {key: value for key, value in options.items() if key not in {'pool_size', 'max_overflow', 'pool_timeout'}}
        engine = create_engine(url, poolclass=NullPool, **options)
        counts, size = run(engine, args.action, args.seed_dir, args.runtime_role)
    except Exception as exc:
        # SQLAlchemy/드라이버 오류에는 원본 URI와 데이터가 있을 수 있어 직접 출력하지 않아요.
        message = str(exc) if isinstance(exc, (PreparationError, ValueError)) else '연결·권한·스키마·CSV 제약을 확인해 주세요. 변경은 롤백했어요.'
        print('❌ ' + message)
        return 1
    finally:
        if engine is not None:
            engine.dispose()
    print(f'✅ PostgreSQL {args.action} 완료했어요.')
    for table, count in counts.items():
        print(f'  {table}: {count}줄')
    print(f'  DB 전체 크기: {size} bytes (Supabase 시스템 자료 포함)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
