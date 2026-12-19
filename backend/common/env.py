"""비밀 설정 파일을 한곳에서 선택해요. 실제 환경변수가 파일보다 우선해요."""
import os
from pathlib import Path

from dotenv import dotenv_values, load_dotenv


def load_environment(base_dir: Path) -> Path:
    """프로젝트 .env의 ENV_FILE에는 외부 파일 경로만 저장할 수 있어요.

    쉼표로 여러 파일을 줄 수 있어요 (예: supabase.env,gemini.env). 앞 파일 값이 먼저예요.
    돌려주는 값은 첫 번째 파일이에요.
    """
    local_file = base_dir / '.env'
    pointer = os.getenv('ENV_FILE')
    if pointer is None:
        pointer = dotenv_values(local_file).get('ENV_FILE') if local_file.is_file() else None
    selected: list[Path] = []
    for part in (pointer or '').split(','):
        if not part.strip():
            continue
        path = Path(part.strip()).expanduser()
        if not path.is_absolute():
            path = base_dir / path
        if not path.is_file():
            raise RuntimeError('ENV_FILE이 가리키는 설정 파일이 없어요. 경로를 확인해 주세요.')
        selected.append(path)
    if not selected:
        selected = [local_file]
    for path in selected:
        load_dotenv(path, override=False)
    return selected[0]
