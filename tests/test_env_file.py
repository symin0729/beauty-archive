"""외부 설정 선택과 실제 환경변수 우선순위를 확인해요."""
from pathlib import Path
import pytest
from backend.common.env import load_environment


def test_external_file_and_environment_priority(tmp_path, monkeypatch):
    monkeypatch.delenv('ENV_FILE', raising=False)
    monkeypatch.delenv('BA_ENV_TEST', raising=False)
    external = tmp_path / 'private.env'
    external.write_text('BA_ENV_TEST=external\nBA_PRIORITY_TEST=file\n')
    (tmp_path / '.env').write_text('ENV_FILE=private.env\nBA_ENV_TEST=project\n')
    monkeypatch.setenv('BA_PRIORITY_TEST', 'environment')
    assert load_environment(tmp_path) == external
    import os
    assert os.environ['BA_ENV_TEST'] == 'external'
    assert os.environ['BA_PRIORITY_TEST'] == 'environment'
    monkeypatch.delenv('BA_ENV_TEST')


def test_default_project_file(tmp_path, monkeypatch):
    monkeypatch.delenv('ENV_FILE', raising=False)
    monkeypatch.delenv('BA_ENV_TEST', raising=False)
    (tmp_path / '.env').write_text('BA_ENV_TEST=local\n')
    assert load_environment(tmp_path) == tmp_path / '.env'
    import os
    assert os.environ['BA_ENV_TEST'] == 'local'
    monkeypatch.delenv('BA_ENV_TEST')


def test_missing_explicit_file_fails(tmp_path, monkeypatch):
    monkeypatch.setenv('ENV_FILE', str(tmp_path / 'missing.env'))
    with pytest.raises(RuntimeError, match='ENV_FILE'):
        load_environment(tmp_path)


def test_env_file_accepts_two_files(tmp_path, monkeypatch):
    """12-19: 쉼표로 두 파일(supabase.env, gemini.env)을 함께 읽어요."""
    a, b = tmp_path / 'supabase.env', tmp_path / 'gemini.env'
    a.write_text('EVE_TEST_A=1\n', encoding='utf-8')
    b.write_text('EVE_TEST_B=2\n', encoding='utf-8')
    monkeypatch.delenv('EVE_TEST_A', raising=False)
    monkeypatch.delenv('EVE_TEST_B', raising=False)
    monkeypatch.setenv('ENV_FILE', f'{a},{b}')
    assert load_environment(tmp_path) == a
    import os
    assert os.environ['EVE_TEST_A'] == '1' and os.environ['EVE_TEST_B'] == '2'
