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
