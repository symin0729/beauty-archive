"""QA ENV-01: 로컬 구조 갱신의 데이터 보존·백업·재실행을 확인해요."""
from pathlib import Path
import re
import sqlite3
import pytest

from data.scripts.update_local_db import update_local_db


def test_update_preserves_legacy_user_vanity_and_routines(tmp_path):
    schema = Path('backend/common/schema.sql').read_text()
    schema = schema.replace("('day', 'night', 'sub1', 'sub2', 'main')", "('main', 'sub1', 'sub2')")
    schema = re.sub(r'CREATE TABLE user_vanity_product \([\s\S]*?\n\);', '''CREATE TABLE user_vanity_product (
        user_id INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
        product_id INTEGER NOT NULL REFERENCES product(product_id), added_at TEXT NOT NULL,
        PRIMARY KEY (user_id, product_id)
    );''', schema)
    schema = re.sub(r'CREATE TABLE user_routine_item \([\s\S]*?\n\);', '''CREATE TABLE user_routine_item (
        user_id INTEGER NOT NULL, routine_type TEXT CHECK (routine_type IN ('main','sub1','sub2')),
        category TEXT NOT NULL, product_id INTEGER NOT NULL, added_at TEXT NOT NULL,
        PRIMARY KEY (user_id,routine_type,category),
        FOREIGN KEY (user_id,product_id) REFERENCES user_vanity_product(user_id,product_id) ON DELETE CASCADE
    );''', schema)
    path = tmp_path / 'legacy.db'
    with sqlite3.connect(path) as db:
        db.executescript(schema)
        db.execute('DROP TABLE chat_route_log')
        db.execute("INSERT INTO app_user (user_id,user_type,guest_token,terms_version,terms_agreed_at,created_at) VALUES (1,'guest','qa-token','v1','now','now')")
        db.execute("INSERT INTO product (product_id,goods_no,product_name,brand,category,functional_check_status) VALUES (1,'qa1','QA 가짜 제품','QA','toner','unconfirmed')")
        db.execute("INSERT INTO user_vanity_product VALUES (1,1,'now')")
        db.execute("INSERT INTO user_routine_item VALUES (1,'main','toner',1,'now')")
        db.execute("INSERT INTO analysis_run (analysis_id,user_id,analysis_type,routine_type,product_ids,result_status,result_json,data_version,rule_version,created_at) VALUES (7,1,'routine','main','[1]','pending','{\"old_record\":true}','v1','v1','now')")
    result = update_local_db(path)
    assert result['routine_updated'] and 'chat_route_log' in result['tables']
    assert result['analysis_updated']
    with sqlite3.connect(result['backup']) as backup:
        assert [r[1] for r in backup.execute('PRAGMA table_info(user_vanity_product)')] == ['user_id','product_id','added_at']
        assert backup.execute('SELECT count(*) FROM user_routine_item').fetchone()[0] == 1
    with sqlite3.connect(path) as db:
        assert db.execute('SELECT product_id,opened_at,rating,is_stored FROM user_vanity_product').fetchone() == (1,None,None,0)
        assert db.execute('SELECT routine_type,product_id FROM user_routine_item').fetchone() == ('main',1)
        db.execute("INSERT INTO user_routine_item VALUES (1,'night','toner',1,'now')")
        assert db.execute('SELECT analysis_id,result_json FROM analysis_run').fetchone() == (7,'{"old_record":true}')
        db.execute("INSERT INTO analysis_run (user_id,analysis_type,routine_type,product_ids,result_status,result_json,data_version,rule_version,created_at) VALUES (1,'routine','night','[1]','pending','{}','v1','v1','now')")
        assert db.execute('PRAGMA foreign_key_check').fetchall() == []
    assert update_local_db(path)['backup'] is None

    # 원래 연결이 깨진 DB는 중간 구조 변경까지 모두 되돌리고 백업을 남겨요.
    broken = tmp_path / 'broken.db'
    with sqlite3.connect(broken) as db:
        db.executescript(schema)
        db.execute("INSERT INTO user_vanity_product VALUES (999,999,'now')")
    with pytest.raises(ValueError, match='갱신을 취소'):
        update_local_db(broken)
    with sqlite3.connect(broken) as db:
        assert len(db.execute('PRAGMA table_info(user_vanity_product)').fetchall()) == 3
        assert db.execute('SELECT * FROM user_vanity_product').fetchone() == (999,999,'now')
    assert list(tmp_path.glob('broken.before-update-*.db'))


def test_current_schema_is_unchanged(tmp_path):
    path = tmp_path / 'current.db'
    with sqlite3.connect(path) as db:
        db.executescript(Path('backend/common/schema.sql').read_text())
    assert update_local_db(path) == {'backup': None, 'columns': [], 'tables': [], 'routine_updated': False, 'analysis_updated': False}
