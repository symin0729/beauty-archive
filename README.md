# Beauty Archive

내 화장대 제품의 성분을 정리하고 비교해 보여 주는 서비스 (MVP, 마감 12/15).

- 처음이라면: [`docs/00_팀작업방식.md`](docs/00_팀작업방식.md)를 읽고, AI 채팅창에 `시작`이라고 쓰세요.
- 문서 목록: [`docs/README.md`](docs/README.md)

---

## 처음 한 번: 설치

**Python 3.11**이 필요합니다 (팀 전원 통일). 저장소 폴더에서 아래를 순서대로 실행합니다.

### Mac

```bash
python3.11 -m venv .venv
```
```bash
source .venv/bin/activate
```
```bash
pip install -r requirements.txt
```

### Windows

```bash
py -3.11 -m venv .venv
```
```bash
.venv\Scripts\activate
```
```bash
pip install -r requirements.txt
```

- 첫 줄(가상환경 만들기)은 **처음 한 번만** 합니다.
- 둘째 줄(가상환경 켜기)은 **터미널을 새로 열 때마다** 합니다. 켜지면 줄 앞에 `(.venv)`가 보입니다.
- 셋째 줄(설치)은 처음과 **`requirements.txt`가 바뀌었을 때** 합니다.
- `.venv` 폴더는 Git에 올라가지 않습니다 (각자 컴퓨터에만 있음).

### 비밀 값 파일 (.env)

`.env.example`을 복사해 `.env`를 만듭니다. 값은 단톡방에서 받아 **직접** 붙여 넣습니다. `.env`는 Git에 올라가지 않습니다.

```bash
cp .env.example .env
```

- `DATABASE_URL`을 비워 두면 저장소 폴더의 `beauty_archive.db`(개발용 SQLite)를 씁니다.

---

## 개발용 DB 만들기

> ⏳ 준비 중: `data/scripts/build_db.py`는 M이 만들고 있습니다. 완성되면 여기에 실행 방법을 적고 공지합니다.

- DB 파일(`*.db`)은 Git에 올리지 않습니다. seed CSV(`data/seed/`)가 바뀌었다는 공지가 오면 DB를 다시 만듭니다.

---

## 서버 켜기

가상환경을 켠 상태에서:

```bash
uvicorn main:app --reload
```

- 브라우저에서 `http://127.0.0.1:8000/docs` → API 목록이 보이면 성공입니다.
- 끄려면 터미널에서 `Ctrl + C`.
- `--reload`: 코드를 저장하면 서버가 알아서 다시 켜집니다.

## 테스트

```bash
pytest
```

- 모두 `passed`면 성공입니다. 실패하면 화면을 캡처해서 M에게 보내 주세요.

---

## 폴더 구조 (요약)

```
main.py              서버 시작점 (라우터 등록만)
backend/
  config.py          설정 (DB 주소, 데이터·규칙 버전)
  common/            여러 기능이 같이 쓰는 코드 (db, errors, auth, templates)
  features/<기능>/    기능별 API·화면 주소·로직 (M)
frontend/
  base.html          모든 화면의 기본 틀 (H)
  common/            공통 부품 (H)
  features/<기능>/    기능별 화면 템플릿 (H)
  assets/            CSS·이미지 (/static 주소)
data/seed/           DB에 들어가는 CSV (J)
tests/               테스트
docs/                문서
```

자세한 규칙은 [`docs/01_공통규칙.md`](docs/01_공통규칙.md)에 있습니다.
