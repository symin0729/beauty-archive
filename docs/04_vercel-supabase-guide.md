# J의 Supabase 무료 DB + M의 Vercel 연결 안내서

> 관리: M · 작성·수정: 2026-12-18 · 대상: 배포를 처음 해 보는 J와 M
> 역할: **J는 Supabase Free DB를 만들고, M은 본인 Vercel 앱과 J의 DB를 연결해요.**
> 상태: Supabase Free DB 연동 및 Vercel 배포가 완료되었어요. Python 3.12 패키지 및 PostgreSQL 환경에서 동작해요.
> 기존 Cloud SQL 안내서를 Supabase 방식으로 교체했어요. GCP 가입·결제 계정·서비스 계정 키는 이번 구성에 필요하지 않아요.

## 1. 누가 무엇을 하는지 먼저 확인해요

```text
사용자 휴대폰 / PC
        ↓ HTTPS
M의 Vercel: FastAPI + Jinja2 화면 + API
        ↓ PostgreSQL 연결 (TLS 암호화, 공유 연결 풀)
J의 Supabase Free: 제품·사용자·화장대·분석 기록 저장
```

Vercel은 앱 실행, Supabase는 DB 보관을 맡아요. 기존 화면과 Python 백엔드는 함께 배포해요. Supabase Auth로 로그인 기능을 바꾸거나 프론트에서 DB를 직접 호출하는 작업은 하지 않아요.

| 담당 | 할 일 | 읽을 곳 |
|---|---|---|
| M | 기존 Vercel 계정·무료 플랜 조건·코드 준비 | 2·3장 |
| J | 본인 Supabase 계정으로 Free 조직·프로젝트 생성 | 4장 |
| J | DB 연결 주소와 비밀번호를 확인하고 M에게 전달 | 5·6장 |
| M | PostgreSQL 테이블 생성·seed 적재·연결 검사 | 7장 |
| M | 본인 Vercel에 환경변수 등록·배포 | 8장 |
| M + J | 화면·저장·무료 사용량 확인 | 9·10장 |
| M → J | 필요할 때 데이터 보관·연결 종료·프로젝트 정리 | 11장 |

**J는 4 → 5 → 6장만 먼저 진행하면 돼요.** M이 준비하는 동안 빈 DB를 만들어도 괜찮아요. J는 Vercel 계정을 만들거나 백엔드 코드를 고칠 필요가 없어요. M과 J의 서비스 계정은 서로 달라도 돼요.

한 번에 한 절만 진행하고 완료 표시를 확인해요. 화면 언어·업데이트에 따라 메뉴 위치가 달라지면 같은 이름의 항목을 찾아요.

## 2. [J + M] 무료 사용 조건을 확인해요

### 2-1. Supabase Free로 유지해요

- J가 **Free 조직**에 프로젝트를 만들어요. 이미 유료 조직이 있으면 그 안에 만들지 않아요.
- Free 플랜은 사용 중 요금을 청구하지 않아요. 한도를 계속 초과하면 사용 제한이 적용될 수 있어요.
- 유료 플랜 전환, IPv4 부가 기능, 유료 백업·사용자 도메인 등 추가 상품은 선택하지 않아요. 무료 프로젝트 생성 과정에서 카드 등록·결제를 요구하면 중단하고 Free 조직인지 확인해요.
- 무료 DB는 프로젝트당 **500MB**, 일반 외부 전송은 **5GB**예요. 파일 저장 공간과 DB 저장 공간은 별도 항목이에요.
- 활동이 적으면 약 1주 뒤 일시 중지될 수 있어요. 시연 전 J가 프로젝트 상태를 확인하고, 중지되어 있으면 콘솔의 복원·재개 안내를 따라요.

현재 로컬 SQLite DB는 약 15MB이고 제품 1,600개·성분 2,751개·제품-성분 연결 59,598줄이 있어요. PostgreSQL의 실제 크기는 다르므로 적재 후 사용량을 확인해요. 제품 이미지 주소가 아닌 이미지 파일을 별도로 업로드하면 파일 공간도 따로 사용해요.

**30일 체험이 아니에요.** Free 플랜을 유지하는 동안 무료 한도 안에서 사용하고, 정책 변경·중지 조건은 공식 안내를 확인해요.

근거: [무료 플랜 요금표](https://supabase.com/pricing), [Free 플랜 비용 정책](https://supabase.com/docs/guides/platform/cost-control), [한도 초과 시 제한](https://supabase.com/docs/guides/platform/billing-faq).

### 2-2. M의 Vercel 계정도 확인해요

1. M이 본인 Vercel 계정으로 로그인해요.
2. Hobby는 개인·비상업 용도인지 확인해요. 사업용이면 플랜을 별도로 검토해요.
3. GitHub 저장소가 조직의 비공개 저장소인지 확인해요. 이런 저장소는 Hobby에 직접 연결할 수 없어요.
4. 저장소 공개·이동으로 해결하려 하지 말고 팀 운영 방식부터 정해요. Hobby의 커밋 작성자 조건도 확인해요.

완료: J의 Supabase 조직은 Free이고, M의 Vercel 계정에서 저장소를 연결할 수 있어요.

근거: [Vercel Hobby](https://vercel.com/docs/plans/hobby), [Git 연결 조건](https://vercel.com/docs/git).

## 3. [M] 배포용 코드를 준비해요

J의 프로젝트 생성은 끝났고, M이 아래 준비 코드를 추가했어요. **실제 Supabase에서 검증되었다는 뜻은 아니에요.**

| 준비 항목 | 반영한 곳 | 상태 |
|---|---|---|
| 팀 Python 3.12 통일(M 결정) | `.python-version`, README, 공통규칙, CI | 기준 반영. 각 팀원의 환경 전환 필요 |
| PostgreSQL 드라이버 | `requirements.txt`의 `psycopg[binary]==3.2.13` | M의 기존 3.11·별도 3.12 환경 설치 완료. 3.12에서 테스트 307개 통과 |
| SSL·작은 연결 풀·prepared statement 비활성화 | `backend/common/db_settings.py`, `db.py` | 연결당 풀 1개, overflow 0, SSL require 이상, prepare_threshold=None |
| 운영 DB 설정 필수 | `backend/config.py` | production에서 DATABASE_URL 누락 및 SQLite 사용 차단 |
| 새 사용자 번호 반환 | `backend/features/profile/repository.py` | SQLite·PostgreSQL 공통 RETURNING 사용 |
| 검색 조건 PostgreSQL 호환 | `backend/features/products/repository.py` | 숫자 0 대신 FALSE 조건, 제품 영문 검색 대소문자 차이 완화 |
| PostgreSQL 스키마 | `backend/common/schema_postgres.sql` | 기존 제약 유지, 사용자·분석·비교 IDENTITY 번호 |
| 빈 DB 초기 적재·기존 자료 보존 갱신 | `data/scripts/postgres_db.py` | 명령 준비. 실제 DB에서 실행 전 |
| 배포 파일 | `.vercelignore` | frontend와 검색용 seed 유지, 로컬 비밀·DB·가상환경 제외 |
| 실제 PostgreSQL 자동 검사 | `tests/test_postgres_integration.py`, CI postgres 작업 | 검사 코드 준비. 로컬 PostgreSQL 부재로 이 환경에서는 실행 전 |

### 3-1. 팀 Python 환경을 준비해요

기존 `.venv`를 지우거나 덮어쓰지 않아요. M·H·J가 각각 Python 3.12 설치 여부를 확인하고 새 환경을 만들어요.

```bash
python3.12 --version
python3.12 -m venv .venv312
source .venv312/bin/activate
python -m pip install -r requirements.txt
python -m pytest -q
```

Windows에서는 `py -3.12 -m venv .venv312`, `.venv312\Scripts\Activate.ps1`을 사용해요. 패키지 다운로드·설치에는 인터넷 접근 허용이 필요할 수 있어요. 설치가 실패하면 그대로 배포하지 말고 오류를 확인해요.

`.python-version`으로 Vercel Python 3.12를 지정했어요. `main.py`의 `app`을 사용하는 기존 FastAPI 진입점과 frontend 폴더는 유지해요. Vercel 자동 감지·실제 빌드·실제 템플릿 표시는 배포에서 확인해야 해요.

완료 기준: 3.12 환경의 패키지 설치·테스트 통과 후 7장을 진행해요. 로컬 SQLite 테스트 통과가 PostgreSQL 실검증을 대신하지는 않아요.

근거: [Vercel Python 버전](https://vercel.com/docs/functions/runtimes/python), [Supabase DB 연결](https://supabase.com/docs/guides/database/connecting-to-postgres), [Psycopg 설정](https://www.psycopg.org/psycopg3/docs/advanced/prepare.html).

## 4. [J] 회원가입부터 무료 DB 생성까지 따라 해요

**이 절은 Supabase에 한 번도 가입하지 않은 J를 위한 순서예요.** PC 브라우저로 진행해요. 터미널·코드 입력·프로그램 설치는 필요 없어요. 각 단계의 완료 표시를 확인한 다음 넘어가요.

### 4-1. 시작 전에 준비해요

- J가 직접 확인할 수 있는 이메일과, 받은 메일을 열 수 있는 상태를 준비해요.
- 비밀번호를 저장할 개인 비밀번호 관리자를 준비해요. 공유 문서나 단체 채팅에 저장하지 않아요.
- 이 안내서를 한 탭에 열고, Supabase는 새 탭에서 열면 번갈아 보기 편해요.

처음 보는 용어는 다음처럼 생각하면 돼요.

| 화면에 나오는 말 | 쉬운 뜻 |
|---|---|
| Account | J가 Supabase 관리 화면에 로그인하는 계정 |
| Organization | 프로젝트를 모아 두는 공간. 회사가 없어도 만들 수 있어요 |
| Project | 이번 앱의 DB와 관리 기능이 들어 있는 작업 공간 |
| Database password | 앱이나 적재 도구가 DB에 접속할 때 쓰는 비밀번호 |
| Region | DB 서버가 놓이는 지역 |

완료: 이메일을 열 수 있고, 비밀번호를 개인적으로 보관할 준비가 됐어요.

### 4-2. 이메일로 Supabase에 회원가입해요

**이 안내서는 이메일 가입을 기본으로 설명해요. GitHub 계정이 없어도 돼요.**

1. [Supabase 회원가입 화면](https://supabase.com/dashboard/sign-up)을 새 탭으로 열어요.
2. 화면에 **Create a new account** 또는 **Get started**가 보이는지 확인해요. **Sign in**은 기존 회원 로그인이고, **Sign up**이 새 가입이에요.
3. **Email** 칸에 J가 실제로 확인할 수 있는 이메일을 입력해요.
4. **Password** 칸에는 Supabase 로그인용 비밀번호를 새로 정해 입력해요. 화면의 길이·문자 조건을 따라요. 다른 사이트 비밀번호와 다르게 정하고 개인 비밀번호 관리자에 저장해요.
5. 약관·개인정보 안내를 읽고 **Sign up**을 눌러요. 사람 확인 화면이 나오면 직접 완료해요.
6. 이메일 확인 안내가 나오면, 입력한 이메일의 받은편지함을 열어요.
7. Supabase 가입 확인 메일 안의 **이메일 확인 링크**를 눌러요. 버튼 문구는 Confirm·Verify 등으로 보일 수 있어요. 코드를 요구하는 화면이라면 메일의 코드를 본인이 직접 입력해요.
8. Supabase 화면으로 돌아와요. 로그인 화면이 나오면 방금 만든 **이메일 + Supabase 로그인 비밀번호**로 로그인해요.
9. 조직 만들기나 프로젝트 목록 화면이 보이면 가입이 끝난 거예요.

**이미 GitHub를 사용하는 J의 선택 방법:** 가입 화면의 **Continue with GitHub**를 누르고, J 본인 계정인지 확인한 뒤 표시된 권한 안내에 동의해 진행할 수도 있어요. 이 방법을 골랐다면 다음 로그인도 같은 GitHub 방식으로 해요. 이메일 가입과 GitHub 가입을 번갈아 시도해 계정을 중복으로 만들지 않아요.

| 가입 중 막힌 곳 | 이렇게 해요 |
|---|---|
| 확인 메일이 안 와요 | 스팸함·프로모션함과 입력한 이메일 오타를 확인해요. 재전송 버튼이 있으면 한 번 누르고 가장 최근 메일을 사용해요 |
| 확인 링크가 만료됐어요 | 가입·로그인 화면의 재전송 안내를 따라 새 메일을 받아요 |
| 이미 가입된 이메일이라고 나와요 | Sign in으로 이동해요. 로그인 비밀번호가 기억나지 않으면 Forgot password로 재설정해요 |
| GitHub 권한 화면이 나와요 | 본인 GitHub 계정인지와 요청 권한을 읽어요. 모르는 조직 권한을 임의로 추가하지 말고 M과 확인해요 |
| 결제 카드 입력 화면이 나와요 | 회원가입을 위해 유료 결제를 진행하지 않아요. Free 가입·조직 선택 경로인지 확인해요 |

확인 메일·일회용 코드·로그인 비밀번호를 M이나 AI 채팅에 보내지 않아요.

완료: **J 본인 계정으로 Supabase 관리 화면에 로그인했어요.** 아직 DB를 만든 것은 아니에요.

근거: [Supabase 실제 회원가입 화면](https://supabase.com/dashboard/sign-up).

### 4-3. 무료 조직(Organization)을 만들어요

1. 처음 로그인했을 때 조직 생성 화면이 나오면 그 화면에서 진행해요.
2. 프로젝트 목록이 먼저 나오면 상단 조직 선택 메뉴에서 **New organization / Create organization**을 찾아요. 보이지 않으면 [조직 생성 화면](https://supabase.com/dashboard/new)을 열어요.
3. 이름(Name)에는 예를 들어 `beauty-archive-demo`를 입력해요. 팀 내부에서 알아볼 이름이면 돼요.
4. 조직 유형(Type) 같은 추가 질문이 있으면 개인·학습 등 실제 사용 목적에 맞게 선택해요. 회사 정보가 없다면 개인 선택지가 있는지 확인해요.
5. 요금제(Plan)는 반드시 **Free / $0**로 정해요. **Pro / $25** 등 유료 항목을 고르지 않아요.
6. **Create organization** 또는 생성 버튼을 눌러요.
7. 조직 이름과 Free 플랜이 표시되는지 확인해요. 이미 Free 조직이 만들어져 있다면 새 조직을 반복 생성하지 않아도 돼요.

화면이 바로 프로젝트 만들기로 넘어가면 조직이 자동 선택되어 있을 수 있어요. 선택된 조직과 Free 여부를 확인한 다음 진행해요.

완료: J가 사용할 **Free 조직 하나**를 만들었어요. J가 회사나 사업자를 만들었다는 뜻은 아니에요.

### 4-4. 그 조직 안에 DB 프로젝트를 만들어요

1. **New project / Create project**를 눌러요.
2. **Organization** 선택에서 4-3장의 Free 조직이 맞는지 확인해요.
3. **Project name**에는 `beauty-archive-demo`를 입력해요. 조직과 프로젝트 이름이 같아도 서로 다른 항목이에요.
4. **Database password**에서 **Generate a password** 기능이 있으면 사용해요. 없으면 길고 무작위인 비밀번호를 만들어 입력해요.
5. 생성된 비밀번호를 개인 비밀번호 관리자에 **“Beauty Archive DB 비밀번호”**라는 이름으로 보관해요. 프로젝트를 만든 뒤 원래 값이 다시 표시되지 않을 수 있어서 지금 저장해요.
6. **Region**을 선택해요. 한국 사용자라면 서울이 목록에 있는지 확인하고 M과 사용할 지역을 맞춰요. 없다면 가까운 지원 지역을 M과 정해요. 나중에 간단히 바꿀 수 있다고 가정하지 않아요.
7. 다른 옵션은 이름·설명을 읽고 기본값을 확인해요. 유료 추가 기능을 선택하지 않아요. 연결·API 노출 관련 옵션은 M이 7장에서 점검하므로 모르는 설정을 임의로 바꾸지 않아요.
8. 화면의 조직·프로젝트 이름·지역·Free 여부와 비밀번호 보관을 다시 확인해요.
9. **Create new project / Create project**를 눌러요.
10. DB를 준비 중이라는 화면에서는 기다려요. 진행 중에 생성 버튼을 다시 눌러 중복 프로젝트를 만들지 않아요.
11. 준비가 끝나 프로젝트 홈이나 관리 메뉴가 보이면 다음 단계로 넘어가요.

| 혼동하기 쉬운 비밀번호 | 누가·어디에 쓰나 | M에게 전달하나 |
|---|---|---|
| Supabase 로그인 비밀번호 | J가 관리 화면에 로그인해요 | 전달하지 않아요 |
| GitHub 비밀번호 | GitHub 로그인 방식을 골랐을 때 J가 써요 | 전달하지 않아요 |
| **Database password** | M의 적재 도구·앱이 DB에 연결해요 | 6장의 별도 비밀 전달 경로로만 전달해요 |

완료: 프로젝트 홈이 열렸고, **DB 비밀번호를 J만 볼 수 있는 곳에 저장했어요.** 아직 제품 CSV를 업로드하지 않아요. 테이블·데이터 적재는 M이 7장에서 진행해요.

### 4-5. Free 여부와 M에게 줄 기본 정보를 확인해요

1. 조직 이름을 눌러 조직 설정의 **Billing / Subscription / Plan** 항목을 찾아요. 프로젝트 설정과 조직 설정이 따로 있을 수 있어요.
2. **현재 플랜이 Free**인지 확인해요. 화면의 Pro 가격·Upgrade 버튼은 광고나 전환 안내일 수 있으므로, 현재 선택된 플랜 표시를 읽어요. Upgrade를 누르지 않아요.
3. 프로젝트로 돌아와 **Settings / Project Settings → General** 또는 프로젝트 개요에서 프로젝트 이름과 **Project ID / Reference ID / Project Ref**를 확인해요. 메뉴 표기는 달라질 수 있어요.
4. **Project Ref**는 프로젝트를 구별하는 영문·숫자 식별자예요. 이름과 구분해서 메모해요. 대시보드 주소의 `/project/` 뒤에도 식별자가 표시될 수 있어요.
5. 프로젝트 개요·연결 정보에서 지역과 DB 이름을 확인해요. 기본 DB 이름은 보통 `postgres`예요. 별도로 `beauty_archive` DB를 만들지 않아요.
6. Free 조직·프로젝트 이름·Project Ref·지역을 6-1장의 전달표에 옮겨 적어요. DB 비밀번호는 그 표에 적지 않아요.

완료: **Free 프로젝트 생성 확인 + DB 비밀번호 보관 + 전달할 기본 정보 메모**까지 끝났어요. 이제 5장에서 연결 주소 두 개를 확인하면 돼요.

### 4-6. 여기까지 끝났는지 확인해요

- [ ] J 본인 계정으로 가입·로그인했어요.
- [ ] 이메일 가입을 골랐다면 메일 확인을 마쳤어요.
- [ ] 조직의 현재 플랜이 Free예요.
- [ ] `beauty-archive-demo` 프로젝트가 정상적으로 열려요.
- [ ] DB 비밀번호를 개인적으로 보관했어요.
- [ ] 프로젝트 이름·Project Ref·지역을 메모했어요.
- [ ] 유료 플랜·유료 추가 기능을 선택하지 않았어요.

## 5. [J] M에게 줄 두 가지 연결 주소를 확인해요

1. 4장에서 만든 프로젝트 홈을 열어요. 다른 프로젝트가 열려 있으면 상단 프로젝트 이름을 눌러 `beauty-archive-demo`를 선택해요.
2. 화면 위쪽의 **Connect(연결)** 버튼을 찾아 눌러요. 연결 방법을 고르는 창이 열려요.
3. 표시 형식(Type / Format)이 있으면 **URI**를 선택해요.
4. Method / Connection method에서 아래 연결 방식을 하나씩 선택해요. **Transaction pooler**, **Session pooler**처럼 바로 표시될 수도 있고, Shared pooler를 선택한 뒤 모드를 고를 수도 있어요.
5. 각 방식의 URI 옆 **복사 아이콘**으로 값을 복사해요. 화면의 **Host·Port·User·Database** 값도 해당 방식과 일치하는지 확인해요.

화면의 호스트·사용자 이름·DB 이름은 그대로 사용해요. **Copy**는 복사하는 버튼이고, 이때 M의 앱에 자동으로 연결되는 것은 아니에요.

| 용도 | 선택할 연결 방식 | 일반적인 포트 | 누가 사용하나 |
|---|---|---|---|
| Vercel 앱 실행 | **Shared pooler → Transaction mode** | `6543` | M이 DATABASE_URL로 사용 |
| 초기 테이블·CSV 적재 | **Shared pooler → Session mode** | `5432` | M이 로컬 적재 도구에 사용 |

여기서 pooler는 여러 요청이 DB 연결을 나눠 쓰도록 도와주는 중간 연결 창구예요. 같은 프로젝트여도 두 주소의 용도가 달라요.

1. Transaction pooler URI를 복사해 개인 보관 위치에 저장해요.
2. Session pooler URI도 별도로 저장해요. **Direct connection과 Session pooler는 포트가 같을 수 있어도 다른 방식이에요.**
3. Free의 Direct connection은 기본 IPv6이고, shared pooler는 IPv4로 연결할 수 있어요. 연결이 안 된다고 유료 IPv4 추가 기능을 구입하지 않아요.
4. 주소에 `[YOUR-PASSWORD]` 같은 빈칸이 있으면 실제 비밀번호가 아직 들어가지 않은 템플릿이에요. URI 템플릿과 비밀번호를 구분해 M에게 전달해요.
5. pooler 사용자 이름은 보통 `postgres.프로젝트식별자` 형태예요. 앞부분만 보고 `postgres`로 줄이지 않아요.

**모양만 보여 주는 예시**예요. 아래 주소는 실제 접속용이 아니에요.

```text
Transaction:
postgresql://postgres.PROJECT_REF:[YOUR-PASSWORD]@POOLER_HOST:6543/postgres

Session:
postgresql://postgres.PROJECT_REF:[YOUR-PASSWORD]@POOLER_HOST:5432/postgres
```

호스트 이름을 예시에서 만들어 쓰지 말고 콘솔에서 복사해요. 프로젝트 URL(`https://...supabase.co`)·publishable/anon 키·service_role 키는 PostgreSQL 연결 문자열의 대체 값이 아니에요. **이번 방식은 DB 접속을 사용하므로 Supabase API 키를 전달할 필요가 없어요.**

완료: Transaction·Session pooler URI와 DB 비밀번호를 구분해 보관했어요.

근거: [연결 방식·IPv4·풀러 포트](https://supabase.com/docs/guides/database/connecting-to-postgres).

## 6. [J → M] 연결 정보를 전달해요

### 6-1. 일반 전달표

아래 표에는 비밀번호 없는 정보만 적어요. 실제 DB 주소 전체는 비밀번호가 포함될 수 있어 일반 요청함에 붙이지 않아요.

```text
Supabase Free DB 생성 완료
조직 요금제: Free 확인 완료 / 확인 필요
프로젝트 이름:
Project Ref:
리전:
DB 이름(콘솔 값):
PostgreSQL 버전(확인되면):
Transaction pooler URI: 별도 전달 완료 / 예정
Session pooler URI: 별도 전달 완료 / 예정
DB 비밀번호: 별도 전달 완료 / 예정
시연 예정일:
```

### 6-2. 비밀 값 별도 전달

1. J와 M이 사용하는 비밀번호 관리자의 제한 공유 기능이나, M만 열 수 있는 접근 제한·만료 파일 공유 방법을 정해요.
2. 그 경로로 **두 pooler URI와 DB 비밀번호**를 M에게만 전달해요. GitHub·문서·작업 기록·단체 채팅·AI 채팅에는 비밀 값을 적지 않아요.
3. M은 로컬 비밀 설정과 Vercel 환경변수에 직접 등록해요. `.env`를 읽어 화면에 출력하거나 실제 주소를 코드에 적지 않아요.
4. M이 수신 확인을 하면 임시 공유 링크를 회수해요. J가 이때 DB 비밀번호를 바꾸면 앱 연결도 끊기니, 변경은 M과 맞춰요.

J는 프로젝트·Free 사용량을 관리하고, M은 연결 코드·데이터 적재·Vercel을 관리해요. 대시보드 공동 관리가 필요하면 공식 멤버 초대 기능을 검토하고 로그인 계정 자체는 공유하지 않아요.

완료: M이 두 URI와 비밀번호를 받았고, J는 프로젝트를 Free로 유지하고 있어요.

## 7. [M] PostgreSQL 준비·테이블 생성·데이터 적재를 해요

### 7-1. 연결 주소를 코드 설정에 맞춰요

1. 앱의 Psycopg 3 연결에는 URI 시작을 `postgresql+psycopg://`로 맞춰요. 단순 `postgresql://`는 다른 드라이버를 선택할 수 있어요.
2. 앱의 `DATABASE_URL`에는 Transaction pooler 주소를 사용해요.
3. 로컬 적재 도구의 `MIGRATION_DATABASE_URL`에는 Session pooler 주소를 사용해요. 이 변수는 `postgres_db.py`에서만 읽고 앱 런타임에서는 읽지 않아요.
4. 비밀번호에 `@`, `:`, `/`, `#`, `%` 같은 문자가 있으면 URL 인코딩이 필요해요. 비밀번호를 임의로 지우지 말고 M이 로컬에서 정확하게 인코딩해 넣어요. 이미 인코딩된 값에 이중 인코딩하지 않아요.
5. SSL은 최소 `sslmode=require`로 설정해요. 이미 물음표가 있는 URI에는 옵션을 `&`로 이어야 하므로 중복 여부를 확인해요.
6. Transaction pooler에 맞게 Psycopg의 자동 prepared statement를 끄고(`prepare_threshold=None`), 풀 크기·overflow·timeout을 작은 값으로 검증해요.

접속 문자열의 모양은 다음과 같아요. **실제 값으로 바꿔 로컬 비밀 설정에만 저장해요.**

```text
DATABASE_URL=postgresql+psycopg://POOLER_USER:ENCODED_PASSWORD@POOLER_HOST:6543/postgres?sslmode=require
MIGRATION_DATABASE_URL=postgresql+psycopg://POOLER_USER:ENCODED_PASSWORD@POOLER_HOST:5432/postgres?sslmode=require
```

### 외부 폴더에 비밀 설정을 보관하는 경우

M의 비밀 값은 `/Users/msy/env/.env`에 두고 프로젝트의 `.env`에는 아래 경로만 지정할 수 있어요.

```dotenv
ENV_FILE=/Users/msy/env/.env
```

**2026-12-19부터 M은 비밀 값을 두 파일로 나눠 함께 읽어요.** `ENV_FILE`에 쉼표로 여러 파일을 줄 수 있어요(앞 파일 값이 먼저).

| 파일 | 들어 있는 것 |
|---|---|
| `/Users/msy/env/supabase.env` | `DATABASE_URL`, `MIGRATION_DATABASE_URL` |
| `/Users/msy/env/gemini.env` | `GEMINI_API_KEY` |

```dotenv
ENV_FILE=/Users/msy/env/supabase.env,/Users/msy/env/gemini.env
```

- ⚠️ 이렇게 두면 **로컬 서버·이브 모델 시험·일부 챗봇 테스트도 배포 Supabase DB를 써요.** 로컬에서 화장대 담기·비교를 하면 배포 DB에 기록돼요. 로컬 DB로 작업하려면 명령 앞에 `ENV_FILE=/Users/msy/env/gemini.env`를 붙여요(터미널 값이 `.env`보다 우선).
- 비밀 파일은 본인만 읽게(`chmod 600`) 두고, 값을 화면에 출력하지 않아요.

외부 파일에 `MIGRATION_DATABASE_URL`·`DATABASE_URL` 등 실제 설정을 입력해요. ENV_FILE을 지정하면 프로젝트 .env의 나머지 값 대신 외부 파일을 읽어요. 서버와 적재 도구 모두 같은 규칙을 사용하고, 터미널·Vercel에 직접 등록한 환경변수는 파일 값보다 우선해요. 파일 변경 후 서버를 다시 켜요. Vercel에는 M 컴퓨터의 ENV_FILE 경로를 넣지 않아요.

### 7-2. 실행 전 확인해요

**M이 실행해요. J의 프로젝트를 대상으로 하므로 실행할 DB와 시점을 J와 맞춰요.** 비밀번호·전체 URI는 AI 채팅·문서·Git에 넣지 않아요.

1. 3장의 Python 3.12 환경과 패키지 설치를 마쳐요.
2. 저장소 루트의 로컬 `.env`에 `MIGRATION_DATABASE_URL`을 직접 입력해요. **Session pooler(보통 5432)**의 관리자 연결이에요. `.env.example`에는 형식만 있어요.
3. `DATABASE_URL`에는 나중에 검증한 런타임 역할의 Transaction pooler를 넣어요. 두 변수는 용도가 달라요.
4. 프로젝트가 정확한지 대시보드에서 확인하고 다른 앱이 쓰는 DB가 아닌지 확인해요.
5. 현재 데이터·스키마를 이미 쓰고 있다면 백업·보관 방법부터 정해요. `init`은 앱 테이블이 하나라도 있으면 중단해요.
6. seed 최신본을 확인하고 아래 검사를 실행해요. 오류가 있으면 적재하지 않아요.

```bash
python data/scripts/check_seed.py
```

`product_allergens.csv`도 필수예요. 이 도구는 원본 CSV를 고치거나 자동 재생성하지 않아요. 파일이 없거나 오래됐다면 기존 알레르기 생성 절차로 준비하고 seed 검사를 다시 해요.

### 7-3. 빈 DB에 앱 테이블과 seed를 처음 넣어요

**처음 한 번만** 아래 명령을 실행해요.

```bash
python data/scripts/postgres_db.py init
```

하는 일은 다음과 같아요.

- PostgreSQL 앱 테이블만 만들어요. Supabase 시스템 스키마는 건드리지 않아요.
- 앱 테이블에 대한 PUBLIC·anon·authenticated·service_role 기본 접근 권한을 회수해요(해당 역할이 존재하는 경우).
- 모든 필수 CSV를 검사하고 숫자·참/거짓을 PostgreSQL 자료형으로 변환해요.
- 제품·성분 번호를 유지하고 외래 키 순서로 적재해요.
- 생성과 적재를 하나의 트랜잭션으로 처리해요. 오류가 나면 이 작업의 변경 전체가 취소돼요.
- 새 사용자·분석·비교 번호는 PostgreSQL IDENTITY가 생성해요. 사용자 자료를 CSV에서 가져오지 않으므로 별도 사용자 시퀀스 재설정은 하지 않아요.

성공하면 `✅ PostgreSQL init 완료했어요.`와 테이블별 줄 수, DB 전체 크기가 나와요. 접속 주소·비밀번호·사용자 자료 원문은 출력하지 않아요. DB 크기는 Supabase 시스템 자료까지 포함하며 Usage 표시와 다를 수 있어요.

실패했다면 명령을 무작정 반복하지 말고 단계·접속 방식·권한·seed 검사 결과를 확인해요. 구체적인 드라이버 오류는 비밀 값 노출을 피하려고 도구가 그대로 출력하지 않아요.

### 7-4. 런타임 전용 DB 역할을 준비해요

관리자 `postgres` 비밀번호를 앱 운영용으로 계속 사용하지 않아요.

1. M이 Supabase 관리 화면의 역할 관리 기능 또는 SQL Editor에서 **새 전용 LOGIN 역할**을 만들어요. 예시 이름은 `beauty_archive_app`이에요.
2. 길고 무작위인 별도 비밀번호를 직접 생성·보관해요. SUPERUSER·BYPASSRLS·CREATEDB·CREATEROLE 권한과 다른 역할 멤버십은 부여하지 않아요. 기존 역할을 재활용하지 않아요.
3. 역할 생성은 비밀 값을 다루므로 아래 도구가 비밀번호를 만들거나 받아서 출력하지 않아요. 관리 화면에서 직접 처리해요.
4. 관리자 Session 연결을 유지한 상태에서 앱 권한을 부여해요.

```bash
python data/scripts/postgres_db.py grant-runtime --runtime-role beauty_archive_app
```

이 명령은 사전 표 SELECT, 사용자 표 SELECT·INSERT·UPDATE·DELETE, 사용자·분석·비교 시퀀스 USAGE, public 스키마 USAGE만 추가해요. 이미 다른 곳에서 부여된 권한을 모두 정리하는 감사 도구는 아니므로 **새 전용 역할**로 준비해요.

5. 런타임 역할의 Transaction pooler 연결을 `DATABASE_URL`에 직접 설정해요. 사용자명은 콘솔의 pooler 형식을 따라 `beauty_archive_app.PROJECT_REF`처럼 구성하고 실제 연결로 검증해요. 관리자 비밀번호와 혼동하지 않아요.
6. J와 함께 이 프로젝트를 다른 앱이 사용하지 않는지 확인한 뒤 **Data API 사용을 끄는 설정**을 확인해요. 프론트에 anon/service_role 키를 추가하거나 테이블 접근을 전면 개방하지 않아요.

이 구성은 기존 FastAPI의 사용자별 접근 검사를 사용해요. Supabase Auth·프론트 직접 DB 호출로 바꾸지 않아요. 추후 Data API를 켜려면 별도의 권한·RLS 설계가 필요해요.

### 7-5. 연결·저장 동작을 확인해요

관리자 Session 연결로 테이블 건수와 DB 크기를 확인해요.

```bash
python data/scripts/postgres_db.py check
```

이 명령은 자료를 바꾸지 않아요. 이후 앱을 런타임 Transaction 연결로 실행해요.

```bash
uvicorn main:app --reload
```

- 새 비회원 생성이 되는지 확인해요.
- 한글 검색·영문 검색·제품 상세·성분 화면을 확인해요.
- 화장대 추가·루틴 분석·제품 비교·기록 재조회가 되는지 확인해요.
- 다른 시크릿 창의 사용자가 기존 기록을 조회하지 못하는지 확인해요.
- 테스트 사용자 하나의 ‘내 정보 전체 지우기’가 그 사람 자료만 삭제하는지 확인해요.

검증은 테스트 목적으로 만든 사용자로만 해요. 실제 사용자 자료로 삭제를 시험하지 않아요. 앱 시작·Vercel 빌드에서 적재 도구는 실행하지 않아요.

### 7-6. 나중에 제품 seed만 갱신해요

DB 초기 생성이 끝난 뒤 J가 seed 최신본을 전달하면, 서비스 이용 시간을 피해서 M이 실행해요.

```bash
python data/scripts/check_seed.py
python data/scripts/postgres_db.py refresh
python data/scripts/postgres_db.py check
```

- 기존 사용자·프로필·화장대·루틴·분석·비교 기록을 지우지 않아요.
- 기준 사전은 기본 키로 추가·갱신하고, 제품-성분 등 연결표는 최신 CSV와 맞춰요.
- 사전의 기존 번호가 최신 CSV에서 빠졌거나 제품 번호에 다른 goods_no를 재사용하려 하면 중단해요. 이런 변경은 별도 이관 검토가 필요해요.
- 갱신 전체가 한 트랜잭션이며 오류 시 취소돼요. 테이블 잠금으로 서비스 요청이 잠시 기다릴 수 있어요.
- 여러 적재 작업의 중복 실행을 막는 잠금을 사용해요. 스키마 변경 도구가 아니므로 새 열·새 제약 추가는 별도 마이그레이션이 필요해요.

### 7-6-1. 이미 만든 DB에 새 표만 더해요 (`migrate`) `[2026-12-19]`

`init`은 빈 DB에서만 돌아요. 이미 운영 중인 DB에 **새 표**가 생기면 `migrate`로 그 표만 더해요. 지금 대상: 이브 답변 검사 기록 `chat_guard_log`(사용자 번호·질문 원문 없음, planning/11 §8.4), 이브 Gemini 사용량 `chat_usage_counter`(사용자 칸은 해시, §5.4). 이브 질문 처리 단계 기록 `chat_route_log`(질문 원문·사용자 번호 없음, planning/11 v2.6, 2026-12-21 추가 — 발표 후 실행).

이브 Gemini를 켤 때 Vercel 환경변수: `GEMINI_API_KEY`(유료 키), `CHATBOT_MODE=live`, 선택 `GEMINI_MODEL`(모델 시험 결과), `LLM_DAILY_LIMIT`(기본 2000), `EVE_USER_PER_MINUTE`(기본 10). 바꾼 뒤 Redeploy.

```bash
python data/scripts/postgres_db.py migrate
python data/scripts/postgres_db.py grant-runtime --runtime-role beauty_archive_app
python data/scripts/postgres_db.py check
```

- 없는 표만 만들고(`CREATE TABLE IF NOT EXISTS`) 기존 표·자료는 건드리지 않아요. 여러 번 실행해도 결과가 같아요.
- `grant-runtime`을 다시 돌려야 앱이 새 표에 기록(INSERT)할 수 있어요.
- **새 코드를 배포한 뒤 `refresh`·`check`보다 먼저** 실행해요. 새 표가 없으면 `check`가 "필요한 앱 테이블이 없어요"로 멈춰요. (앱 답변 자체는 기록 실패와 상관없이 나가요.)

### 7-7. 현재 검증 상태를 구분해요

Python 3.12.16의 별도 검증 환경 `/private/tmp/beauty-archive-py312-check`에 고정 패키지를 설치했고, `pip check`에서 의존성 오류가 없었어요. 3.12에서 **테스트 307개 통과·1개 건너뜀**을 확인했어요. 건너뛴 항목은 실제 PostgreSQL 통합 검사이며 로컬 서버가 없어 실행하지 않았어요. 실제 Supabase 검증도 아직이에요. 기존 3.11 `.venv`는 유지했고, 임시 검증 환경은 시스템 정리로 사라질 수 있으므로 지속적인 개발은 3-1장의 `.venv312` 환경을 사용해요.

CI에는 Python 3.12 + 격리된 PostgreSQL 17에서 초기 적재·전용 역할·비회원 생성·검색·화장대·분석·비교·사용자 격리·seed 갱신 보존을 검사하는 작업을 추가했어요. 아직 커밋·푸시하지 않아 CI 실행 결과는 없어요. 실제 Supabase의 TLS·pooler·런타임 역할 연결 검증은 CI와 별도로 필요해요.

완료 기준: 3.12 패키지 설치·테스트 통과 + 실제 Supabase 적재 + Transaction 연결로 기능 검증 후에만 8장 배포를 진행해요.

## 8. [M] Vercel에 J의 DB를 연결하고 배포해요

### 8-1. 프로젝트 설정

1. M의 Vercel 계정으로 로그인해요. 기존 앱 프로젝트가 있으면 그 프로젝트를 열어요. 새 프로젝트라면 [새 프로젝트](https://vercel.com/new)에서 GitHub 저장소를 Import해요.
2. **Root Directory**는 `main.py`가 있는 저장소 최상위로 정해요. `frontend/`만 선택하지 않아요.
3. FastAPI 진입점은 `main.py`의 `app`이에요. Vercel 감지·Python 버전·빌드 설정은 3장에서 검증한 구성을 써요.
4. Build Command에 `uvicorn --reload`, SQLite 재생성, seed 적재를 넣지 않아요. Output Directory는 정적 프론트 앱처럼 임의로 지정하지 않아요.
5. Production Branch는 팀이 검증한 배포 브랜치로 맞춰요. 기존 팀 정책은 main 기준이며 M이 팀 머지 절차를 지켜 준비해요. main·develop에 직접 커밋·푸시하지 않아요.

**실행 지역 확인 (2026-12-18):** Supabase DB는 서울(`ap-northeast-2`)이에요. Vercel 프로젝트의 **Settings → Functions → Function Regions**에서 **Seoul (`icn1`)**을 선택하고 저장해요. 이어서 **Deployments → 현재 운영 배포의 ⋯ → Redeploy**로 재배포해요. 실행 지역은 화면에서 직접 관리하며, 저장소에 지역 지정용 `vercel.json`은 두지 않아요. 이 설정은 다음 배포부터 적용되므로 기존 배포에 바로 적용됐다고 판단하지 않아요. 운영 배포 완료 후 공개 HTML 응답의 `x-vercel-id`에서 함수 실행 지역을 확인하고, 동의 후 이동·검색·화장대·분석의 응답을 다시 비교해요. 응답이 여러 지역을 거치면 앞쪽 지역만 보지 말고 함수 실행 지역도 확인해요. DB 주소·비밀번호·저장된 데이터는 바꾸지 않아요.

근거: [Vercel 실행 지역 설정](https://vercel.com/docs/functions/configuring-functions/region), [지역 목록](https://vercel.com/docs/regions).

### 8-2. 환경변수 입력

**Settings → Environment Variables** 또는 최초 Import 화면의 환경변수 영역을 열어요.

| 이름 | 입력할 값 |
|---|---|
| `APP_ENV` | `production` |
| `DATABASE_URL` | 7장에서 검증한 **런타임 DB 역할의 Transaction pooler URI**. Psycopg 드라이버·인코딩·SSL 포함 |
| `AUTH_SECRET` | M이 생성한 길고 무작위인 문자열 |

1. 환경은 먼저 **Production**을 선택해요. Preview·Development에는 운영 DB 주소를 함께 넣지 않아요. 미리보기에 필요하면 별도 테스트 DB를 준비해요.
2. `AUTH_SECRET`은 가상환경을 켠 M의 터미널에서 아래 명령으로 만들고 결과를 직접 등록해요. 채팅·문서에 붙이지 않아요.

   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

3. `MIGRATION_DATABASE_URL`은 로컬 적재용이므로 Vercel에 등록하지 않아요. Supabase API 키도 현재 방식에는 필요하지 않아요.
4. 예전 안내서의 `DB_BACKEND`, `INSTANCE_CONNECTION_NAME`, `DB_NAME`, `DB_USER`, `DB_PASS`, `GCP_SERVICE_ACCOUNT_JSON`은 이번 Supabase 구성에서 사용하지 않아요. 이전에 등록했다면 M이 값의 사용 여부를 확인하고 정리해요.
5. 저장하고 **Deploy**해요. 기존 배포의 값을 바꿨다면 **Deployments → Redeploy**로 새 배포에 적용해요.
6. Build Logs에서 설치 성공, Runtime Logs에서 실제 요청 성공을 확인해요. DB 비밀번호·URI가 로그에 남지 않게 해요.

완료: Production 배포가 Ready이고, 다음 장의 저장 검증을 시작할 수 있어요.

근거: [Vercel FastAPI 배포](https://vercel.com/docs/frameworks/backend/fastapi), [Vercel 환경변수](https://vercel.com/docs/environment-variables).

## 9. [M + J] 실제 주소에서 확인해요

Ready만으로 배포 검증이 끝난 것은 아니에요.

- [ ] 시작 화면·CSS·이미지가 정상적으로 보여요.
- [ ] 동의를 직접 선택한 뒤 비회원 시작이 돼요.
- [ ] 한글 제품 검색·상세 조회가 돼요.
- [ ] 화장대에 제품을 추가하고 새로고침해도 남아요.
- [ ] 루틴 분석·제품 비교가 되고 기록이 저장돼요.
- [ ] 시크릿 창의 새 사용자가 기존 사용자의 화장대를 볼 수 없어요.
- [ ] 내 정보 전체 지우기가 해당 사용자의 데이터만 지워요.
- [ ] 같은 브라우저 재방문 시 저장 내용이 남아요. 비회원 쿠키를 지우면 기존 방문자로 인식되지 않을 수 있어요.
- [ ] `/dev/preview`는 열리지 않아요. 카카오 로그인은 production에서 준비 중 안내가 나와요.
- [ ] 다른 기기에서도 시연 주소가 열려요. Vercel 로그인 보호 화면이 나오면 M이 공유 범위·Deployment Protection을 확인해요.
- [ ] J가 Supabase Usage에서 DB 크기·전송량을 확인해요. DB가 약 15MB로 시작한다고 월 전송도 15MB로 고정되는 것은 아니에요.

M은 동시 요청 때 연결 수가 과도하게 늘지 않는지 확인하고, J는 Free 한도·일시 중지 상태를 확인해요. 무료로 유지하려고 서비스가 정상인 척 가짜 데이터를 보여 주지 않아요.

## 10. 막혔을 때 확인해요

| 현상 | 먼저 확인할 것 | 담당 |
|---|---|---|
| 결제·카드 등록을 요구해요 | 조직이 Free인지, 유료 옵션을 선택했는지 | J |
| Free 프로젝트를 더 만들 수 없어요 | 활성 무료 프로젝트 한도·기존 프로젝트. 다른 프로젝트를 임의로 삭제하지 않아요 | J |
| DB가 일시 중지됐어요 | 프로젝트 상태·공식 재개 안내. 시연 전에 복원과 조회 확인 | J |
| `Network is unreachable` / IPv6 오류 | Direct 대신 shared pooler 주소인지 | M |
| `Tenant or user not found` | pooler 사용자 전체 이름·Project Ref·호스트 조합 | M + J |
| 비밀번호 인증 실패 | DB 비밀번호·URL 인코딩. Supabase 로그인 비밀번호와 달라요 | M + J |
| prepared statement 오류 | shared transaction pooler와 Psycopg prepare_threshold=None 설정 | M |
| `too many connections` | 풀 크기·overflow·함수 동시 실행 수 | M |
| 테이블 없음 / permission denied | 스키마·seed 적재 DB·런타임 역할 권한 | M |
| 시작 시 500 오류 | 실제 Runtime Logs·새 사용자 번호 반환·DATABASE_URL 설정 | M |
| 패키지 설치 실패 | Build Logs의 첫 오류·Python 버전·고정 패키지 | M |
| 환경변수가 적용되지 않아요 | Production에 등록했는지·Redeploy 여부 | M |
| CSS·템플릿이 안 보여요 | frontend 폴더 배포 포함·static 경로 | M |
| 사용량 한도 알림 | Usage 확인·불필요한 호출 줄이기. 유료 업그레이드부터 하지 않아요 | J + M |

오류를 공유할 때는 오류 문장·시각·단계만 적고 비밀번호와 전체 연결 주소는 가려요. 같은 오류를 두 번 시도해도 안 되면 멈추고 M과 확인해요.

## 11. [M → J] 시연 후 유지하거나 정리해요

Free 프로젝트는 30일이 됐다고 자동 유료 전환되는 체험 구성이 아니에요. 계속 쓸 경우 Free 한도·중지 정책을 확인하며 유지해요. 시연을 완전히 끝낼 경우에만 아래 정리를 해요.

1. M과 J가 제품 데이터·사용자 기록 중 보관할 것을 정해요. seed CSV에는 사용자 화장대·분석 기록이 없어요.
2. 필요하면 M이 Session pooler 또는 지원되는 Direct 연결로 내보내기·복구 절차를 준비해요. Transaction pooler를 백업용으로 그대로 쓰지 않아요.
3. M이 Vercel 앱 중단·방문 안내를 처리하고 DB 연결을 종료해요.
4. J는 M의 확인 후 프로젝트 설정의 삭제 항목에서 **정확한 프로젝트 이름·식별자**를 확인해요. 삭제는 되돌릴 수 없으니 보관 여부를 먼저 확인해요.
5. 삭제를 선택했다면 J가 직접 최종 확인해요. 이 문서가 프로젝트 삭제를 실행하는 것은 아니에요.
6. M이 Vercel·로컬의 해당 DB 비밀 설정을 정리하고, J와 M이 임시 공유 링크·보관 파일도 정리해요.
7. 유지하는 DB의 비밀번호를 바꿀 때는 M이 앱 환경변수 변경·재배포까지 함께 진행해요.

## 12. 연결된 팀 문서도 확인해요

Python 3.12 기준·PostgreSQL 준비 코드·검사·이 안내서를 반영했어요. 배포 원본의 Cloud Run·Cloud SQL 표기는 실제 Vercel 검증 결과에 맞춰 정리해야 하며, 실제 Supabase·Vercel 연결 완료를 뜻하지 않아요.

| 담당 | 다음 구현 단계에서 맞출 곳 |
|---|---|
| M | 실제 배포 검증 후 공통규칙 0장·MVP 범위 S5의 배포 기준 확정. Python 3.12·README·.env.example은 반영 |
| M | 이 문서 3·7·8장의 실제 코드 상태·도구 실행 명령·DB 역할 |
| J | Supabase Free 프로젝트·연결 정보 전달·사용량 확인, seed 최신본 검사 |
| H + M | 공개 전 처리방침의 실제 문의처와 화면 표시 점검. 현재 코드는 예시 주소예요 |

### 화면이 느릴 때 확인할 것 (2026-12-21)

- 여러 제품의 사실 정보(전성분·기능성·알레르기·오일류·문헌 근거·출처)는 제품마다 요청하지 않고 종류별로 묶어 조회해요. 제품 수에 비례한 DB 왕복을 줄이며, 화면 표시·분석 기준은 그대로예요. 요청 사이에 사용자 정보나 제품 사실을 캐시하지 않아요.
- DB 연결 풀 크기만 늘리면 서버리스 인스턴스가 늘 때 연결 한도를 소진할 수 있어요. 현재 모듈 단위 연결 재사용·작은 풀·prepared statement 비활성화를 유지해요.
- 운영 설정은 Vercel 함수 실행 지역과 Supabase DB 지역이 가까운지, Transaction pooler 주소를 사용하는지 확인해요. 이 코드 수정으로 대시보드 설정이 자동으로 바뀌지는 않아요.
- 개선 여부는 같은 화장대·같은 화면에서 첫 요청과 연속 요청을 나눠 비교해요. 로컬 SQL 조회 횟수가 줄었다고 운영 응답 시간이 같은 비율로 줄었다고 판단하지 않아요.

근거: [Supabase 서버리스 연결](https://supabase.com/docs/guides/database/connecting-to-postgres), [Vercel 함수 지역](https://vercel.com/docs/functions/configuring-functions/region).

## 변경 이력

| 날짜 | 내용 | 작성 |
|---|---|---|
| 2026-12-21 | 제품 사실 묶음 조회 최적화와 운영 응답 지연 확인 절차 추가 | M |
| 2026-12-19 | 외부 비밀 파일을 `supabase.env`·`gemini.env`로 나누고 `ENV_FILE`에 쉼표로 함께 지정(로컬도 배포 DB 사용 주의) | M |
| 2026-12-19 | 7-6-1에 `chat_usage_counter`와 이브 Gemini 환경변수 추가 | M |
| 2026-12-21 | 7-6-1 `migrate` 대상에 `chat_route_log` 추가 | M |
| 2026-12-19 | 7-6-1 `migrate` 추가: 이미 만든 DB에 새 표(`chat_guard_log`)만 더하는 방법 | M |
| 2026-12-18 | 별도 Python 3.12 환경 패키지 설치·의존성 검사 완료, 테스트 307개 통과·PostgreSQL 통합 1개 미실행 반영 | M (AI 작성 보조) |
| 2026-12-18 | PostgreSQL 준비 코드·Python 3.12 전환·초기 적재·보존 갱신·전용 역할 명령과 검증 한계 반영 | M (AI 작성 보조) |
| 2026-12-18 | 회원가입 전 준비·이메일 가입과 인증·GitHub 대안·Free 조직·프로젝트 생성·비밀번호 구분·가입 오류·완료 체크리스트를 상세히 추가 | M (AI 작성 보조) |
| 2026-12-18 | 사용자 결정에 따라 Supabase Free로 전환. J의 DB 생성·연결 정보 전달, M의 PostgreSQL 준비·Vercel 연결, 무료 한도·검증 절차로 교체 | M (AI 작성 보조) |
| 2026-12-18 | 이전 안내서에서 J의 DB 생성과 M의 Vercel 연결로 담당 분리 | M (AI 작성 보조) |
| 2026-12-18 | 초보자용 배포 안내서 최초 작성 | M (AI 작성 보조) |
