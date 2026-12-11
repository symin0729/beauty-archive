# M — 백엔드 + 문서 관리 + PR 머지

> 이 문서는 **M만** 고칩니다. 공통 규칙은 [팀 작업 방식](../00_팀작업방식.md)에 있습니다.
> 브랜치: `feature/work_M` · 고치는 폴더: `backend/`, `docs/` · 내가 원본인 문서: [공통규칙](../01_공통규칙.md), [API 명세서](../02_api-spec.md), [MVP 범위](../planning/01_mvp-scope.md), [결정표](../planning/03_api-decisions.md)

---

## 1. 내가 만드는 것

- **서버와 API** (`backend/features/<기능>/`의 `routes.py`·`service.py`·`repository.py`·`schemas.py`)
- **화면 주소** (`pages.py`): 서비스 데이터를 받아 H의 템플릿을 채워 보냄
- **DB**: `backend/common/schema.sql`, `data/scripts/build_db.py` (J의 seed를 **검사**하고 DB 만들기), `product_allergens.csv` 만드는 스크립트
- **문서**: API 명세서와 공통규칙을 화면설계서·데이터 약속 변경에 맞춤
- **PR 머지**: H·J의 PR을 하루 1~2번 확인하고 머지 (Merge commit)

---

## 2. 할 일 카드 (마감 12/15, 위에서부터)

> **1번이 가장 급합니다.** H가 이걸 기다립니다.

- [x] **1. 프로젝트 뼈대**: `main.py`, `requirements.txt`(Python 3.11 기준, 버전 고정), `backend/config.py`, `backend/common/auth.py`(임시로 사용자 1), `frontend/base.html`(빈 틀), README(Mac·Windows 가상환경 방법) → PR·머지 → 작업 기록에 **"모두: 뼈대 올렸어요, 설치하세요"** + 단톡방 공지
- [x] 2. `backend/common/schema.sql` (12-11)
- [x] 2-0. `data/scripts/build_db.py` **최소판**: 표 만들기 + seed CSV가 있으면 넣기, README 실행 방법 → 공지 "모두: DB 만들기"
- [x] 2-3. **개발용 화면 미리보기** `/dev/preview` + 가짜 데이터 (S-00, S-00-1, S-01), API 명세서 5-2 템플릿에 넘기는 값 (12-11) → H가 API 없이 화면 확인. 다른 화면은 그 화면을 만들 때 가짜 데이터 추가
- [ ] 2-2. `build_db.py` **검사 기능** (J의 CSV가 들어온 뒤): 열 이름·순서, 필수 값, 코드값(1.5), 번호 연결 → 틀린 줄을 쉬운 말로 출력
- [x] 2-1. `product_allergens.csv` 만드는 스크립트 (J의 `products.csv`·`allergens.csv`로, 데이터 약속 3-7·4-1·4-4) (12-11, DB 만들 때 자동 실행)
- [x] 3. 시작·프로필: `POST /start`, 4-12~4-15, 4-22 전체 지우기, `GET /privacy` (12-11. 처리방침 문의처만 ❓ → `config.py` `PRIVACY_CONTACT`)
- [x] 4. 제품 검색: 4-1, 4-2 (12-11)
- [x] 5. 화장대·루틴: 4-3~4-7, 4-20 (12-11)
- [ ] 6. 통합 분석 #1: 4-8, 4-10
- [ ] 7. 제품 간 비교와 기록 저장: 4-11, 4-18

**매일**
- [ ] H·J 문서의 요청함에서 나에게 온 요청 확인 → 처리하면 내 작업 기록에 `H-1 처리: …`
- [ ] PR 확인·머지 (base가 `develop`인지, 담당 폴더 밖을 고치지 않았는지, `<!-- 충돌확인필요 -->`가 남지 않았는지)
- [ ] 막힌 팀원 캡처에 답하기

---

## 3. 요청이 왔을 때 (문서 맞추기)

| 받은 요청 | 할 일 |
|---|---|
| H: 화면에 새 데이터·동작 필요 | API 명세서에 주소·필드 추가 → 버전 올림(v1.1 → v1.2) → 백엔드 구현 → 작업 기록에 `H-1 처리: API 명세서 v1.2, 4-3에 sort 추가` |
| H: 화면 흐름·문구만 바뀜 | API 명세서 5장(주소·폼 이름), 공통규칙 부록 A만 맞춤 (화면별 동작은 화면설계서 8장이 원본) |
| J: 데이터 약속 바뀜 (열 추가·삭제, 뜻 변경) | 공통규칙 부록 B, `schema.sql`, `build_db.py` 검사 규칙 맞춤 → 작업 기록에 `J-1 처리` |
| J: 새 코드값·화면에 보이는 내용 변경 (J 문서 3-2 "다") | 결정표에 올려 팀이 정함 → 공통규칙 1.5 또는 API 명세서 반영 |
| `build_db.py` 검사에서 J의 seed 오류 발견 | 내 요청함에 J에게 "products.csv 12번째 줄 category 값 오류"처럼 적기 |
| 범위·정책이 바뀌는 큰 변경 | 결정표에 새 묶음(I 다음 알파벳)으로 올려 팀이 정한 뒤 반영 |

- 미정 항목은 혼자 정하지 않고 결정표에 올립니다 (공통규칙 7장).

---

## 4. 예시 프롬프트

```
docs/01_공통규칙.md를 따라서 해 줘. 나는 M, 백엔드야.
할 일: 프로젝트 뼈대 (결정표 E-2). main.py, requirements.txt(Python 3.11), backend/config.py,
backend/common/auth.py(get_current_user_id 임시로 1), frontend/base.html 빈 틀, README(Mac·Windows 가상환경·설치·서버 켜기).
먼저 만들 파일과 내용을 설명해 주고, 내가 OK하면 시작해 줘. 커밋은 하지 마.
```

```
H와 J 문서의 요청함에서 나에게 온 요청 중 아직 처리 안 한 것을 보여 주고,
각각 API 명세서·공통규칙의 어디를 고쳐야 하는지 알려줘.
```

---

## 5. 요청함 (내가 다른 사람에게 보낸 요청)

| 번호 | 날짜 | 받는 사람 | 요청 | 상태 |
|---|---|---|---|---|
| M-1 | 12-11 | J | **데이터 샘플·질문 답·일정** (급함, 아래 "M-1 자세히"를 그대로 따라 하기) | 보냄 |
| M-2 | 12-11 | H | **로고·심볼 파일 위치 확인** (아래 "M-2 자세히") | 보냄 |
| M-3 | 12-11 | H | **화면설계서 확인 + 🔶 고르기 + 오늘 할 일 S-01** (아래 "M-3 자세히") | 보냄 |
| M-4 | 12-11 | H | **시작·프로필·확인·처리방침 템플릿 4개** (서버 준비 끝남, 아래 "M-4 자세히") | 보냄 |

### M-1 자세히 (J의 AI가 이 순서대로 안내)

**왜:** M이 오늘(12-11) DB 표(`backend/common/schema.sql`)를 데이터 약속 3장대로 만듭니다. 실제 데이터가 약속과 맞는지, 분석 엔진에 쓸 성분 표준화가 언제 나오는지 알아야 12/15에 맞출 수 있습니다.

**① 샘플 넣기 (오늘)**
- 지금 가진 데이터에서 **제품, 전성분, 성분 표준화** 세 가지를 **각 5줄씩** 뽑아, 고치지 않은 그대로 `data/raw/samples/`에 CSV로 저장합니다.
  - 파일 이름 예: `sample_products.csv`, `sample_ingredients_raw.csv`, `sample_standardized.csv`
  - 아직 없는 것(예: 성분 표준화)은 건너뛰고, 작업 기록에 "아직 없음"이라고 적습니다.
  - `data/raw/`는 참고용이라 DB에 들어가지 않습니다. 개인정보나 API 키가 들어 있으면 넣지 않습니다.
- 그 샘플을 [데이터 약속](../03_data-contract.md)과 비교합니다 → [J 문서](J_데이터.md) 3-1 프롬프트. 결과 표(가·나·다)를 J 작업 기록 아래에 붙여 둡니다.

**② 데이터 약속 6장 질문에 답하기 (오늘)** — J 할 일 카드 2번과 같습니다. 이 순서로 먼저:
1. #1 최종 기준 데이터는 언제, 몇 개, 어떤 파일로 나오나
2. #1-1 제품을 늘려도 기존 `product_id`를 그대로 두나
3. #2 성분 표준화 "첫 50개"가 그대로인가, 어떤 제품으로 할지 (시연할 루틴 5단계 제품 + 비교할 새 제품, 성분이 서로 겹치는 조합)
4. #7 카테고리가 5종(`cleanser`, `toner`, `ampoule`, `lotion/cream`, `suncare`) 말고 더 있나
5. #3 `verification_status`를 어느 열로 정할지
- 답은 데이터 약속 6장 표에 적고(J 원본), 버전을 올립니다. 모르는 건 "모름"이라고 적어도 됩니다.

**③ 일정 확인 (오늘 답)** — M이 제안한 날짜입니다. 어려우면 바꿔서 적어 주세요.

| 언제까지 | 넣을 파일 (`data/seed/`) | 없으면 |
|---|---|---|
| 12-12 밤 | `products.csv` 시연용 50개 | 검색·화장대 화면을 가짜 데이터로만 확인 |
| 12-13 오후 | 그 50개의 `ingredients.csv` + `product_ingredients.csv` (성분 표준화) | **분석 결과가 전부 "판정 보류"** (가장 급함) |
| 12-13 밤 | `allergens.csv`, `functional_claims.csv`, `sources.csv` | 그 칸만 "정보 없음" |
| 12-14 오전 | 데이터 고정 (더 바꾸지 않음) | 시연 직전 오류 위험 |

- 50개가 어려우면 **30개로 줄여도 됩니다.** 대신 시연 조합은 꼭 들어가야 합니다.

**끝나면 (J가 할 일)**
- J 작업 기록에 `M-1 처리: 샘플 3개 넣음, 6장 #1·#1-1·#2·#7·#3 답함(데이터 약속 v0.6), 일정 OK(또는 바꾼 날짜)` 한 줄
- 오늘 PR을 올리고, 단톡방에 "M-1 답 올렸어요" 한 줄

### M-2 자세히 (로고·심볼)

**왜:** 새 브랜드 색(Rose Quartz `#F7CAC9`, Serenity `#92A8D1`)으로 로고와 심볼을 다시 만들었습니다. 화면에서 쓰려면 `/static`으로 연결되는 `frontend/assets/`에 있어야 해서, H 담당 폴더에 M이 넣었습니다.

**넣은 위치** (`frontend/assets/img/brand/`, SVG 5개)

| 파일 | 쓰는 곳 | 화면에서 부르는 주소 |
|---|---|---|
| `logo/beauty-archive_logo.svg` | 로고 전체 (심볼 + 글자) | `/static/img/brand/logo/beauty-archive_logo.svg` |
| `logo/beauty-archive_wordmark.svg` | 글자만 | `/static/img/brand/logo/beauty-archive_wordmark.svg` |
| `symbol/beauty-archive_symbol.svg` | 움직이지 않는 심볼 | `/static/img/brand/symbol/beauty-archive_symbol.svg` |
| `symbol/symbol_layered.svg` | 두 원이 따로 움직이는 심볼 | `/static/img/brand/symbol/symbol_layered.svg` |
| `symbol/beauty-archive_monogram.svg` | BA 모노그램 (B 분홍, A 파랑) | `/static/img/brand/symbol/beauty-archive_monogram.svg` |

- 바탕은 모두 투명입니다.
- `symbol_layered.svg`의 두 원 이름은 `circle-pink`, `circle-blue`입니다. 겹친 부분 보라색(`#8D85A5`)은 그림이 아니라 CSS `mix-blend-mode: multiply`로 저절로 나옵니다. 움직임을 만들 때 이 설정을 지워지지 않게 해 주세요.
- 움직임 예시(`demo.html`)와 PNG 파일(PPT·문서용)은 저장소 밖 기획 폴더 `뷰티아카이브/01_기획/브랜드/`에 있습니다. 저장소에는 넣지 않습니다.

**끝나면 (H가 할 일)**
- 위치를 확인하고, 바꾸고 싶은 점(폴더 이름, 파일 이름 등)이 있으면 H 요청함에 M에게 적어 주세요.
- H 작업 기록에 `M-2 처리: 로고 위치 확인` 한 줄

### M-3 자세히 (H의 AI가 이 순서대로 안내)

화면 인벤토리가 **화면설계서**(`docs/planning/02_screen-design.md`)로 바뀌었습니다 (H 동의). 자세한 내용은 모두 화면설계서에 있고, 여기는 순서만 적습니다.

1. **읽기**: 화면설계서 맨 위 안내 → 8장 맨 앞 "화면에 보이는 것 / 안 보이는 것" → 9장 맨 위 (피그마에서 쓰는 것·안 쓰는 것)
   - 한 줄 요약: **구조는 화면설계서, 모양은 피그마, 다르면 화면설계서**
2. **고르기 (안 골라도 됨)**: 🔶 기본값 중 바꾸고 싶은 것만 표의 "H 결정" 칸에 체크하거나 M에게 말하기. **기한: 9장 맨 위에 적힌 날짜. 지나면 기본값으로 확정**
   - 9-2 핑크·블루 역할, 바탕색, 판정 배지 색 / 9-3 글자·버튼·간격 / 8-4 루틴 보는 방식(A 탭, B 피그마식) / 7-6 로딩 막대
3. **오늘 할 일 하나**: S-01 내 화장대 화면 (`frontend/features/vanity/vanity.html`, 화면설계서 8-4). 예시 프롬프트는 H 문서 4장
   - **만든 화면은 미리보기로 확인**: 서버를 켜고 `http://127.0.0.1:8000/dev/preview/vanity` (빈 화장대 `?sample=empty`, 루틴 제품 1개 `?sample=few`). README "화면 미리보기"
   - 가짜 데이터를 템플릿 안에 적지 않기. 템플릿 값 이름은 API 명세서 5-2 (예: `vanity_count`, `routines`)
   - H 문서 예시 프롬프트의 "API가 아직 없으면 가짜 데이터로 보여주고" 줄은 "미리보기(/dev/preview)로 확인하고, 값 이름은 API 명세서 5-2를 따라 줘"로 H가 바꾸기
   - 9-4처럼 `app.css` 맨 위에 색 변수부터 만들기
   - 피그마의 충돌 배너·위험/안전 배지·궁합·트러블 역추적·다이어리·AI루틴은 만들지 않기

**끝나면 (H가 할 일)**
- 고른 것을 화면설계서 "H 결정" 칸에 체크 (H 문서라 H가 직접 고침)
- S-01 화면 캡처를 M에게 보내기
- H 작업 기록에 `M-3 처리: 화면설계서 확인, S-01 …` 한 줄

### M-4 자세히 (H의 AI가 이 순서대로 안내)

시작·프로필·내 정보 지우기·처리방침의 **서버 쪽은 다 만들었습니다** (PR #14). H가 템플릿만 만들면 진짜로 동작합니다. 템플릿이 없을 때는 임시 화면이 뜹니다.

1. **미리보기로 넘어오는 값 보기**: 서버를 켜고 아래 주소를 엽니다 (README "화면 미리보기").
   - `http://127.0.0.1:8000/dev/preview/start` (`?sample=error` 체크 안 했을 때)
   - `http://127.0.0.1:8000/dev/preview/profile` (`?sample=new` 처음, `?sample=error` 빠진 값)
   - `http://127.0.0.1:8000/dev/preview/confirm` (`?sample=vanity_delete` 화장대 삭제)
   - `http://127.0.0.1:8000/dev/preview/privacy` (`?sample=contact` 문의처가 정해진 뒤)
2. **템플릿 4개 만들기** (화면설계서 대로, 값 이름은 API 명세서 5-2, 폼 칸 이름은 5-1)

| 템플릿 | 화면설계서 | 폼 |
|---|---|---|
| `frontend/features/profile/start.html` | 8-1 | `POST /start`, 체크박스 `agree_terms`·`age_confirmed` (값 `on`) |
| `frontend/features/profile/profile.html` | 8-3 | `POST /profile`, 피부 고민은 같은 이름 `skin_concerns` 여러 개. 닉네임 `maxlength="20"`, 직접 입력 `maxlength="50"`. [초기화] `POST /profile/reset`, [내 정보 전체 지우기] `POST /me/delete` |
| `frontend/common/components/confirm.html` | 7-4 | `action` 주소로 POST, `hidden` 목록을 숨김 칸으로, [취소]는 `cancel_url` 링크 |
| `frontend/features/profile/privacy.html` | 8-2 | 없음. 본문은 2-6-1 문구 그대로, `contact`가 없으면 "준비 중" |

   - 안내 문구는 `errors.<칸 이름>`을 그 칸 아래에 보여 주기 (예: `errors.agree_terms`)
3. **진짜로 해 보기**: `http://127.0.0.1:8000/` → 체크 두 개 → 시작 → 프로필 저장 → `/profile`에서 [내 정보 전체 지우기] → 확인 → 다시 시작 화면
   - 저장 후 가는 `/vanity`는 아직 서버가 없어서 "찾을 수 없음"이 떠도 정상
4. **바꾸고 싶은 것**: API 명세서 5-2의 🔶(확인 화면·처리방침에 넘기는 값)이나 5-1 아래 🔶 문구가 불편하면 H 요청함에 적기

**끝나면 (H가 할 일)**
- H 작업 기록에 `M-4 처리: 템플릿 4개` 한 줄 (알 것: `M: 확인 부탁`) → PR

## 6. 작업 기록

| 날짜 | 한 일 | 다른 사람이 알 것 |
|---|---|---|
| 12-11 | 카드 5 화장대·루틴: 4-3~4-7·4-20 API, 화면 주소 /vanity(루틴 탭·선택 삭제)·/vanity/add·삭제 확인·바꿀까요 확인, 미리보기 vanity?sample=select·add (테스트 모두 89개 통과) | H: vanity.html·add.html은 API 명세서 5-2 값으로, 한글 이름은 CATEGORY_LABELS·ROUTINE_LABELS 사용. 미리보기 /dev/preview/add |
| 12-11 | 카드 2-1 알레르기 스크립트: make_product_allergens.py (괄호·기호 떼고 match_names와 정확히 같을 때만), DB 만들 때 자동 실행. 진짜 데이터로 999줄·326개 제품 (테스트 모두 73개 통과) | J: product_allergens.csv는 만들지 않아도 돼요 (DB 만들 때 자동). 모두: 최신본 받은 뒤 DB 다시 만들기 |
| 12-11 | 카드 4 제품 검색: 4-1·4-2 API, /search 화면(화장대 추가·비교 담기·교체), 전성분 나누기 규칙, 미리보기 search. 진짜 데이터 1,691개로 확인 (테스트 모두 66개 통과) | H: search.html은 API 명세서 5-2 값으로, 버튼 주소는 action_urls·remove_urls 그대로 쓰기. 미리보기 /dev/preview/search |
| 12-11 | J의 M-1 답(데이터 약속 v0.6) 반영: `schema.sql`에 `allergen.match_names` 추가, `registration_status` 빈칸 허용, 공통규칙 부록 B·1.5. 테스트 1개 추가 (모두 47개 통과) | **모두: 최신본 받은 뒤 DB 다시 만들기** (DB 표 모양이 바뀜). **J: v0.6 모양 그대로 넣어도 DB가 만들어져요. `taxonomy_version`은 `1.0`으로 맞춰 주세요 (`config.py`·`functions.csv`와 같게)** |
| 12-11 | 진행 상황 공유 방법: 최신본을 받으면 다른 사람 작업 기록의 새 줄을 📢 새 소식으로 보여 줌(`.githooks/post-merge`), 팀 작업 방식 5장 "진행 상황 공유 = 작업 기록 한 줄"·"📢 새 소식이 뜨면", 부록 A "작업 기록 프롬프트", AI가 단계마다 기록할 줄을 먼저 제안 → 허용하면 적음(CLAUDE.md), 커밋할 때 기록이 없으면 📝 알림(`pre-commit`), CLAUDE.md. H에게 M-4 요청 | **모두: 단계가 끝나면 AI가 "📝 작업 기록에 이 줄을 남길까요?"라고 물어요 → 허용 누르기. 빠지면 "작업 기록 남겨줘". 그다음 PR. "알 것" 앞에 받는 사람 이니셜(예: `M: 확인 부탁`)**. H: M-4 확인해 주세요 |
| 12-11 | `GET /privacy` 처리방침 화면 주소 (동의 전에도 열림). 넘기는 값 `terms_version`·`contact` 🔶, 문의처는 ❓라 `None`. 미리보기 `/dev/preview/privacy` + 가짜 데이터 2개. 테스트 2개 추가 (모두 46개 통과). **카드 3번 끝** | **H: `privacy.html` 본문은 화면설계서 2-6-1 그대로, `contact`가 없으면 "준비 중"**. 모두: 처리방침 문의처 정해 주세요 |
| 12-11 | 4-22 내 정보 전체 지우기: `DELETE /api/me`, 화면 주소 `POST /me/delete`(확인 화면 → `confirmed=yes`면 사용자와 모든 데이터·쿠키 지우고 `/`). 확인 화면에 넘기는 값 🔶(API 명세서 5-2), 미리보기 `/dev/preview/confirm` + 가짜 데이터 2개. 화장대 제품 수는 `vanity/service.py`로 셈. 테스트 6개 추가 (모두 44개 통과) | **H: `confirm.html`은 5-2의 `message`·`action`·`confirm_label`·`hidden`·`cancel_url`로 만들기. 미리보기로 확인 가능** |
| 12-11 | 프로필 만듦: JSON API 4-12~4-15(`/api/profile`, `/api/profile/options`), 화면 주소 `GET·POST /profile`, `POST /profile/reset`. 피부 고민은 동의했을 때만 저장, 동의를 풀면 지움. 시각은 한국 시간. 테스트 DB 준비를 `tests/conftest.py`로 모음, 테스트 17개 추가 (모두 38개 통과) | **H: `profile.html`은 5-2대로 값을 받음. 저장 폼은 `POST /profile`, 피부 고민은 같은 이름 `skin_concerns`로 여러 번. 닉네임 `maxlength=20`, 직접 입력 `maxlength=50`** |
| 12-11 | `POST /start`·`GET /` 만듦: 동의·만 14세 체크 → 비회원 사용자 + 쿠키 `ba_guest`(1년) → `/profile`. 다시 오면 `/vanity`. `auth.py`가 진짜 쿠키로 사용자를 찾음(개발용 1번 사용자 규칙 없앰). DB에는 쿠키 값 대신 SHA-256 값만 저장. 테스트 7개 추가 (모두 21개 통과) | **H: 시작 화면 `start.html`의 폼은 `POST /start`, 칸 이름 `agree_terms`·`age_confirmed`. 머지 후 진짜로 눌러 볼 수 있음** |
| 12-11 | 요청 알림을 쉽게 바꿈: 요청마다 "자세히" 파일·줄 위치, AI에게 붙여 넣을 문장, 할 일 순서. 팀 작업 방식 5장 "📬 알림이 뜨면", CLAUDE.md에 "나에게 온 요청 보여줘" | **모두: 알림이 뜨면 👉 1번 문장을 AI에게 붙여 넣기** |
| 12-11 | 최신본 받으면 나에게 온 요청을 터미널에 보여 주는 `.githooks/post-merge` + Git 프롬프트 1에 6번 추가 (H·J·M 입장으로 실행 확인) | **모두: 머지 후 한 번 받으면 다음부터 "📬 ○님께 온 요청"이 뜸** |
| 12-11 | 개발용 화면 미리보기 `/dev/preview` + 가짜 데이터 8개(시작·프로필·내 화장대), API 명세서 5-2, `APP_ENV`(production이면 꺼짐), 테스트 6개 추가 (모두 14개 통과) | **H: 머지되면 README "화면 미리보기"로 화면 확인** |
| 12-11 | 화면 인벤토리 → **화면설계서**로 바꿈 (`02_screen-design.md` v2.0, H 동의): 7장 공통 틀, 8장 화면별 설계 12개, 9장 스타일(로고 색·피그마에서 쓸 것만), API 명세서 6장은 8장으로 옮김. 문서 12개 링크 고침 | **H: M-3 확인해 주세요**, 모두: 화면 문서 이름이 바뀜 |
| 12-11 | 새 브랜드 색으로 로고·심볼 다시 만듦 → `frontend/assets/img/brand/` (SVG 5개, BA 모노그램 포함), PNG·demo는 기획 폴더 | **H: M-2 확인해 주세요** |
| 12-11 | `build_db.py` 최소판 + `functions.csv`·`profile_options.csv` + 테스트 3개 (모두 8개 통과). `config.py`에 `TAXONOMY_VERSION` 🔶 `1.0` | 머지되면 **모두: README대로 DB 만들기** |
| 12-11 | `schema.sql` 작성 (기초 8표 + 프로필 선택지 + 사용자 6표, 트랙 B 보류). 사용자 표 이름은 `app_user`(PostgreSQL 예약어 피함). db.py에 SQLite 외래키 켜기 | 없음 (build_db.py 다음) |
| 12-11 | J에게 M-1 요청: 샘플 5줄, 데이터 약속 6장 답, 데이터 일정 | **J: M-1 확인해 주세요** |
| 12-11 | 프로젝트 뼈대 파일 작성, 설치·테스트 5개 통과·서버 켜짐 확인 (PR 전) | 머지되면 **모두: README대로 설치하세요** |
| 12-11 | 팀 작업 방식(`00_팀작업방식.md`)과 사람별 문서(`team/`) 만듦. 정책 동의 문구 확정, API 명세서 v1.1 | **모두: `시작`이라고 쓰면 AI가 안내함** |
