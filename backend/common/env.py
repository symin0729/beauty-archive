"""비밀 설정 파일을 한곳에서 선택해요. 실제 환경변수가 파일보다 우선해요."""
import os
from pathlib import Path

from dotenv import dotenv_values, load_dotenv


def load_environment(base_dir: Path) -> Path:
    """프로젝트 .env의 ENV_FILE에는 외부 파일 경로만 저장할 수 있어요."""
    local_file = base_dir / '.env'
    pointer = os.getenv('ENV_FILE')
    if pointer is None:
        pointer = dotenv_values(local_file).get('ENV_FILE') if local_file.is_file() else None
    if pointer and pointer.strip():
        selected = Path(pointer.strip()).expanduser()
        if not selected.is_absolute():
            selected = base_dir / selected
        if not selected.is_file():
            raise RuntimeError('ENV_FILE이 가리키는 설정 파일이 없어요. 경로를 확인해 주세요.')
    else:
        selected = local_file
    load_dotenv(selected, override=False)
    return selected
