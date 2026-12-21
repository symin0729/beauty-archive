# Beauty Archive

내 화장대 제품의 성분을 정리하고 비교해 보여 주는 서비스 (MVP, 마감 12/15).

- 처음이라면: [`docs/00_팀작업방식.md`](docs/00_팀작업방식.md)를 읽고, AI 채팅창에 `시작`이라고 쓰세요.
- 문서 목록: [`docs/README.md`](docs/README.md)

---

## 처음 한 번: 설치

**Python 3.12**이 필요합니다 (팀 전원 통일). 저장소 폴더에서 아래를 순서대로 실행합니다.

### Mac

```bash
python3.12 -m venv .venv
```
```bash
source .venv/bin/activate
```
```bash
pip install -r requirements.txt
```

### Windows

```bash
py -3.12 -m venv .venv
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
- `AUTH_SECRET`(회원 로그인 쿠키 서명 키)은 개발에서는 비워 둬도 됩니다. 비우면 서버를 다시 켤 때마다 회원 로그인이 풀려요(비회원은 그대로). **배포(`APP_ENV=production`)에서는 꼭 넣어야 서버가 켜집니다.**

---

## 개발용 DB 만들기

가상환경을 켠 상태에서:

```bash
python data/scripts/build_db.py
```

- `✅ 개발용 DB를 만들었어요`가 보이면 성공입니다. 저장소 폴더에 `beauty_archive.db`가 생깁니다.
- 아직 없는 seed 파일은 "아직 없음 (건너뜀)"으로 나옵니다. 데이터 담당(J)의 CSV가 들어오면 채워집니다.
- `products.csv`·`allergens.csv`가 있으면 `product_allergens.csv`(제품별 알레르기 유발 성분)를 **자동으로 새로 만든 뒤** 넣습니다. 따로 만들려면 `python data/scripts/make_product_allergens.py`.
- DB를 만들기 전에 **seed CSV를 검사**합니다 (데이터 약속 3장: 열 이름·순서, 필수 값, 날짜·숫자·코드값, 번호 연결).
  - `❌ 오류`: 어느 파일 몇 번째 줄이 틀렸는지 알려 주고 **DB를 만들지 않습니다** (쓰던 DB는 그대로). 캡처해서 M에게 보내 주세요.
  - `⚠️ 확인 필요`: DB는 만들어지지만 한 번 봐야 하는 것입니다 (예: `taxonomy_version`이 `config.py`와 다름).
- **검사만** 하고 싶으면 (데이터 담당이 PR 전에): `python data/scripts/check_seed.py`
- `git config core.hooksPath .githooks`를 한 컴퓨터에서는 **푸시할 때 자동으로** 검사합니다 (`.githooks/pre-push`). 이번에 올릴 커밋에 `data/seed/*.csv`가 바뀌었을 때만 돌고, ❌ 오류면 푸시를 막습니다.
- **다시 실행하면 DB를 새로 만듭니다.** 내가 테스트로 넣은 화장대·기록은 지워집니다 (개발용이라 괜찮음).
- DB 파일(`*.db`)은 Git에 올리지 않습니다. seed CSV나 `schema.sql`이 바뀌었다는 공지("모두: DB 다시 만들기")가 오면 다시 실행합니다. Git hook을 설치했다면(`git config core.hooksPath .githooks`) 최신본을 받을 때 자동으로 다시 만들어집니다 (`docs/00_팀작업방식.md` 5장 "🗄️ DB를 다시 만들었다고 뜨면").

---

## 서버 켜기

이미 로컬 DB가 있는데 최신 화면에서 `opened_at` 열이나 루틴 이름 관련 오류가 나면, DB를 지우지 않고 아래 명령으로 구조를 갱신해요.

```bash
python data/scripts/update_local_db.py
```

변경 전 같은 폴더에 `beauty_archive.before-update-날짜.db` 백업을 만들고 기존 제품·화장대·루틴·분석 기록을 보존해요. 이미 최신 구조면 아무것도 바꾸지 않아요. 이 명령은 개발용 SQLite 파일 전용이며 Supabase에는 실행하지 않아요.

가상환경을 켠 상태에서:

```bash
uvicorn main:app --reload
```

- 브라우저에서 `http://127.0.0.1:8000/docs` → API 목록이 보이면 성공입니다.
- 끄려면 터미널에서 `Ctrl + C`.
- `--reload`: 코드를 저장하면 서버가 알아서 다시 켜집니다.

## 화면 미리보기 (개발용)

API가 아직 없어도 만든 화면 템플릿을 **가짜 데이터**로 볼 수 있습니다. 서버를 켠 뒤:

- `http://127.0.0.1:8000/dev/preview` → 화면 목록 (템플릿이 있는지, 가짜 데이터 종류)
- `http://127.0.0.1:8000/dev/preview/vanity` → S-01 내 화장대
- `http://127.0.0.1:8000/dev/preview/vanity?sample=empty` → 화장대가 비어 있을 때
- `http://127.0.0.1:8000/dev/preview/privacy` → S-00-2 개인정보 처리방침 (`?sample=contact` 문의처가 정해진 뒤)
- `http://127.0.0.1:8000/dev/preview/vanity?sample=select` → 선택 삭제
- `http://127.0.0.1:8000/dev/preview/add` → 이전 링크의 추가 확인 (`?sample=already` 이미 있음)
- `http://127.0.0.1:8000/dev/preview/search` → 제품 검색 (`?sample=empty` 결과 없음, `?sample=compare` 비교 담기)
- `http://127.0.0.1:8000/dev/preview/confirm` → 공통 확인 화면 (내 정보 전체 지우기, `?sample=vanity_delete` 화장대 삭제)

템플릿이 아직 없으면 "아직 템플릿이 없어요"와 템플릿에 넘어갈 값을 보여 줍니다. 템플릿을 저장하고 새로고침하면 바로 바뀝니다.
가짜 데이터는 `backend/dev/samples/`에 있고(M 관리), 값 이름은 API 명세서 5-2와 같습니다. 다른 상태가 필요하면 M에게 요청해 주세요.

## 화면 크기와 이동

- 모바일: 화면 폭 전체·하단 4개 탭. 하위 화면은 뒤로 가기·제목·홈 한 줄.
- PC(900px 이상): 흰색 상단 바·탭·넓은 본문, 검색 드롭다운 2열·루틴 가로 배치.
- 화장대는 내가 추가한 제품만, 전체 제품은 검색어 입력 또는 카테고리 선택 후 검색 결과로 표시합니다.
- 검색창 안에서 카테고리를 고르고 검색어를 입력합니다. 검색창을 누르면 바로 아래에 상품 목록이 펼쳐지며, 목록에서 바로 선택합니다. 별도 모달은 없고 바깥 클릭·Esc로 목록을 닫습니다.
- 모바일 메인 상단은 심볼·화면 제목·내 정보 한 줄이며 PC 로고는 유지합니다.
- 검색어를 한 글자씩 입력하면 즉시 결과가 갱신됩니다. 한글은 한 글자 조합이 완료될 때 검색합니다. 카테고리만 골라도 제품을 볼 수 있고, 검색어와 함께 적용할 수 있습니다.
- 제품 찾기에서 바로 화장대에 추가합니다. 루틴은 내 화장대의 보유 제품 목록에서 관리하며, 이미 쓰는 자리는 교체 확인을 거칩니다. 비교 결과의 뒤로 가기는 담은 제품을 유지합니다.
- 시작 화면의 소셜 로그인은 기존 버튼·안내 동작을 유지합니다.
- 상세 기준: [화면설계서 9-4](docs/planning/02_screen-design.md#9-4-구현검수-기준), [API 명세서 5-4](docs/02_api-spec.md#5-4-반응형-표시이동검색-규칙-2026-12-11-사용자-요청).

## 테스트

```bash
pytest
```

- 모두 `passed`면 성공입니다. 실패하면 화면을 캡처해서 M에게 보내 주세요.

---

## 폴더 구조

```
beauty-archive/
├─ README.md               설치·서버 켜기·테스트 방법 (이 파일)
├─ CLAUDE.md / AGENTS.md   AI 작업 규칙 ("시작" 안내)
├─ requirements.txt        패키지 목록 (Python 3.12, 버전 전부 고정)
├─ pytest.ini              테스트 설정
├─ .gitignore              .env, .venv, *.db 제외
├─ .env.example            환경변수 이름만 (실제 값은 .env에)
├─ main.py                 서버 시작점: 라우터 등록, /static 연결, 오류 처리 등록 (CORS 없음)
├─ .githooks/              ── M 담당 ── Git 자동 알림 (설치: git config core.hooksPath .githooks)
│                          pre-commit 충돌이력.md 기록·작업 기록 알림 · pre-push seed 검사 · post-merge 📢 새 소식·🗄️ DB 다시 만들기·✅ 처리된 요청·📬 요청
├─ .github/                ── M 담당 ── GitHub 자동 검사 (팀작업방식 4장)
│                          workflows/ci.yml seed 검사·테스트·📎 문서 연결 지도 댓글 · scripts/check_doc_links.py
│
├─ backend/                ── M 담당 ──
│  ├─ config.py            DB 주소, 데이터·규칙 버전
│  ├─ common/              ── 여러 기능이 같이 씀 ──
│  │  ├─ db.py             DB 연결 (SQLite ↔ Supabase PostgreSQL)
│  │  ├─ errors.py         오류 코드와 오류 응답 모양
│  │  ├─ auth.py           지금 요청한 사람 찾기
│  │  ├─ templates.py      화면 템플릿 설정
│  │  └─ schema.sql        전체 표 정의
│  ├─ dev/                 ── 개발할 때만 (배포에서 꺼짐) ──
│  │  ├─ preview.py        화면 미리보기 /dev/preview
│  │  └─ samples/          미리보기용 가짜 데이터 (API 모양 그대로)
│  └─ features/<기능>/      기능마다 아래 파일
│     ├─ routes.py         JSON API (/api/...)
│     ├─ pages.py          화면 주소 (/vanity 등) → 템플릿을 채워 보냄
│     ├─ schemas.py        주고받는 데이터 모양
│     ├─ service.py        핵심 로직 (routes·pages가 같이 씀)
│     └─ repository.py     DB 읽기·쓰기
│
├─ frontend/               ── H 담당 ──
│  ├─ base.html            모든 화면의 기본 틀 (하단 탭 포함)
│  ├─ common/
│  │  ├─ _macros.html      제품 카드, 판정 배지
│  │  └─ components/       confirm.html(확인 화면), error.html(오류 안내), 근거 상세 시트
│  ├─ features/<기능>/      화면 템플릿 .html (예: profile/start.html, vanity/vanity.html)
│  └─ assets/              /static 주소로 연결
│     ├─ css/app.css       공통 스타일 (크기별 배치는 css/responsive.css)
│     └─ img/              placeholder.png 등
│        └─ brand/         로고(logo/)·심볼(symbol/) SVG
│
├─ data/                   ── J 담당 (scripts는 M) ──
│  ├─ raw/                 (선택) 남기고 싶은 원본만. 수정 금지, DB에 안 넣음
│  ├─ seed/                엑셀에서 만든 CSV (CSV UTF-8). DB에 들어가는 데이터
│  └─ scripts/             build_db.py (seed 검사 + DB 만들기), 알레르기 대조
│
├─ tests/
│  ├─ test_skeleton.py     뼈대 테스트
│  └─ features/<기능>/      기능별 테스트
│
└─ docs/                   문서 (목차는 docs/README.md)
   ├─ 00_팀작업방식.md, 01_공통규칙.md, 02_api-spec.md, 03_data-contract.md
   ├─ planning/            MVP 범위, 화면설계서, 결정표
   └─ team/                H·J·M 할 일 카드, 요청함, 작업 기록
```

### 기능 폴더 (`<기능>` 자리)

| 기능 | 하는 일 | 화면 | 백엔드 | 프론트 |
|---|---|---|---|---|
| `profile` | 시작·정책 동의, 프로필, 개인정보 처리방침, 내 정보 전체 지우기 | S-00, S-00-1, S-00-2 | ✔ | ✔ |
| `products` | 홈, 제품 상세, 제품 검색·정보 | S-00-H, S-01-2, S-01-1, S-03 | ✔ | ✔ |
| `vanity` | 내 화장대, 루틴 | S-01 | ✔ | ✔ |
| `ingredients` | 성분 검색·상세 (Should S9, 12-14) | 성분 검색, 성분 상세 | ✔ | 아직 없음 (H) |
| `analysis` | 분석 엔진, 제품 비교, 기록 | S-02, S-02-1, S-03-1, S-04 | ✔ | ✔ |
| `evidence` | 근거·출처 (Should S3) | 근거 상세 | 아직 없음 (빈 폴더) | 아직 없음 |
| `functional` | 기능성화장품 정보 | 화면 없음 (제품 상세·비교 표·루틴 분석 결과 안에 보임) | **폴더 없음 (12-13 삭제)**. 기능은 `products`(제품 정보의 `functional_tags`)·`analysis/functional.py`(기능성 중복 계산)에 있음 | — |
| `auth` | 소셜 로그인 (Should, 나중에) | S-00 "로그인" | ✔ | — |

- 폴더를 나누는 규칙과 각 파일에 넣지 말아야 할 것은 [`docs/01_공통규칙.md`](docs/01_공통규칙.md) 2.1·3.1·3.2·4.1에 있습니다. 구조를 바꾸면 공통규칙을 먼저 고치고 이 README를 맞춥니다.

## 변경 이력

| 날짜 | 내용 | 작성 |
|---|---|---|
| 2026-12-14 | 기능 폴더 표에 `ingredients`(Should S9 성분 조회) 추가 | M |
| 2026-12-13 | 기능 폴더 표: `functional`(빈 폴더 삭제, 기능은 products·analysis)·`evidence`(Should, 아직 없음)를 실제 상태로 | M |
| 2026-12-11 | 모바일·PC 반응형, 카테고리 내장 즉시 검색·상품 드롭다운, 제품 추가/루틴 관리 분리와 문서 안내 반영 | M 대행(H 담당 업무) |

## Supabase·Vercel 배포 완료 (2026-12-18)

Supabase(PostgreSQL) DB 및 Vercel 배포 환경을 사용해요. 팀 Python 기준은 **3.12**예요. 기존 3.11 `.venv`는 자동 변경되지 않아요. 삭제하지 말고 별도 폴더에 새 환경을 준비해요.

```bash
python3.12 -m venv .venv312
source .venv312/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

Windows는 `py -3.12 -m venv .venv312`, 활성화는 `.venv312\Scripts\Activate.ps1`을 사용해요.
Supabase에는 SQLite용 `build_db.py`를 실행하지 않아요. [배포 안내서](docs/04_vercel-supabase-guide.md) 3·7장의 전용 도구를 사용해요. 실제 DB 연결과 Vercel 배포 검증은 별도로 필요해요.
