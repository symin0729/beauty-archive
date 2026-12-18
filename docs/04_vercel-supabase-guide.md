# J의 Supabase 무료 DB + M의 Vercel 연결 안내서

> 관리: M · 작성·수정: 2026-12-18 · 대상: 배포를 처음 해 보는 J와 M
> 역할: **J는 Supabase Free DB를 만들고, M은 본인 Vercel 앱과 J의 DB를 연결해요.**
> 상태: 절차 안내서예요. 이번 문서 수정에서는 코드 수정·DB 생성·설치·실제 배포를 하지 않았어요.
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

**DB를 만들었다고 바로 배포할 수 있는 상태는 아니에요.** 현재 앱은 SQLite 개발용이라 아래 준비가 남아 있어요. J는 이 작업을 하지 않아요.

| 현재 코드 | M이 준비할 것 |
|---|---|
| 팀 Python 기준 3.11 | Vercel 지원 버전과 호환성 확인. 현재 문서상 3.12~3.15 지원이므로 배포 버전·팀 기준 변경 여부 결정 |
| PostgreSQL 드라이버 없음 | SQLAlchemy + Psycopg 3 드라이버의 호환 버전 고정 |
| 일반 create_engine 연결 | Transaction pooler에 맞는 작은 풀·SSL·prepared statement 설정 |
| SQLite용 schema.sql | PostgreSQL 스키마·자동 증가 번호·외래 키 대응 |
| 프로필 생성의 lastrowid | PostgreSQL에서 새 사용자 번호를 받는 방식 대응 |
| SQLite 전용 build_db.py | 사용자 데이터를 지우지 않는 PostgreSQL 초기화·CSV 적재 도구 |
| DATABASE_URL이 없으면 SQLite 사용 | production에서 필수 DB 주소가 없으면 명확히 실패하도록 처리 |
| 모의 카카오 로그인 | production에서는 비회원으로 시연. 실제 로그인은 별도 작업 |

M이 AI에게 전달할 준비 요청 예시예요.

```text
나는 M이야. CLAUDE.md·공통규칙을 읽고 Supabase Free + Vercel 배포 코드를 준비해 줘.
먼저 바꿀 파일·팀 결정이 필요한 부분을 설명해 줘.
Python 배포 버전과 고정 패키지의 설치 가능 여부를 확인해 줘.
로컬 SQLite 개발은 유지하고, PostgreSQL은 SQLAlchemy + Psycopg 3로 연결해 줘.
DATABASE_URL은 Supabase shared transaction pooler를 사용하고 SSL을 적용해 줘.
Psycopg 자동 prepared statement는 prepare_threshold=None으로 꺼 줘.
연결 풀과 overflow를 작게 제한하고 요청이 끝나면 연결을 반환해 줘.
production에서 DATABASE_URL이 빠지면 SQLite로 넘어가지 말고 실패해 줘.
PostgreSQL 스키마·자동 번호·lastrowid 사용 부분을 대응해 줘.
빈 DB 초기화와 seed 갱신을 구분하고 기존 사용자·화장대·기록을 보존해 줘.
MIGRATION_DATABASE_URL은 적재 도구에만 사용하고 앱 런타임에서는 쓰지 않게 해 줘.
도구의 정확한 실행 명령·권한·성공 메시지를 안내서 7장에 채워 줘.
Supabase Data API를 사용하지 않는 구성과 테이블 접근 권한을 확인해 줘.
배포용 Python·PostgreSQL로 비회원 생성·검색·화장대·분석 기록 저장을 검사해 줘.
main.py의 app 인식, 템플릿·정적 파일 포함도 확인해 줘.
앱 시작·Vercel 빌드에서 DB를 초기화하거나 seed를 자동 적재하지 마.
설치·커밋·푸시·실제 배포는 실행 전에 허용을 받아 줘.
```

`MIGRATION_DATABASE_URL`은 이 안내서에서 제안하는 **추가 구현 예정 변수**예요. 현재 코드에서 자동으로 읽는 변수가 아니에요. M이 도구와 문서를 함께 맞춰야 해요.

완료: M이 코드·검증을 준비했어요. 7장의 명령을 채우고 실제 DB 검증까지 마치기 전에는 연결 완료라고 안내하지 않아요.

근거: [Vercel Python 버전](https://vercel.com/docs/functions/runtimes/python), [Supabase DB 연결](https://supabase.com/docs/guides/database/connecting-to-postgres), [Psycopg prepared statement 설정](https://www.psycopg.org/psycopg3/docs/advanced/prepare.html).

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
3. 로컬 적재 도구의 `MIGRATION_DATABASE_URL`에는 Session pooler 주소를 사용해요. 이 변수는 3장에서 도구를 구현해야 동작해요.
4. 비밀번호에 `@`, `:`, `/`, `#`, `%` 같은 문자가 있으면 URL 인코딩이 필요해요. 비밀번호를 임의로 지우지 말고 M이 로컬에서 정확하게 인코딩해 넣어요. 이미 인코딩된 값에 이중 인코딩하지 않아요.
5. SSL은 최소 `sslmode=require`로 설정해요. 이미 물음표가 있는 URI에는 옵션을 `&`로 이어야 하므로 중복 여부를 확인해요.
6. Transaction pooler에 맞게 Psycopg의 자동 prepared statement를 끄고(`prepare_threshold=None`), 풀 크기·overflow·timeout을 작은 값으로 검증해요.

접속 문자열의 모양은 다음과 같아요. **실제 값으로 바꿔 로컬 비밀 설정에만 저장해요.**

```text
DATABASE_URL=postgresql+psycopg://POOLER_USER:ENCODED_PASSWORD@POOLER_HOST:6543/postgres?sslmode=require
MIGRATION_DATABASE_URL=postgresql+psycopg://POOLER_USER:ENCODED_PASSWORD@POOLER_HOST:5432/postgres?sslmode=require
```

### 7-2. 현재 없는 적재 도구를 먼저 준비해요

**`python data/scripts/build_db.py`는 Cloud DB 적재에 쓰지 않아요.** 현재 SQLite 전용이며 DB를 다시 만드는 도구예요. `.db` 파일을 Supabase에 그대로 올리거나 CSV를 무작정 업로드하지 않아요.

| M이 구현 후 채워야 할 항목 | 현재 상태 |
|---|---|
| 배포용 Python·가상환경·드라이버 버전 | 3장 준비 필요 |
| PostgreSQL 테이블 생성 명령 | 미구현 |
| seed 검사·초기 적재 명령 | PostgreSQL 적재 도구 미구현 |
| 사용자 데이터를 보존하는 seed 갱신 명령 | 미구현 |
| 성공 메시지·건수·DB 크기 확인 명령 | 미구현 |

명령이 미구현인 동안에는 이 단계에서 멈춰요. 안내서 작성만으로 코드가 준비된 것은 아니에요.

도구 준비 후에는 **M의 컴퓨터**에서 아래 순서로 실행해요.

1. Session pooler로 연결할 프로젝트·DB 이름을 확인해요. URI·비밀번호는 출력하지 않아요.
2. M이 검토한 PostgreSQL 스키마로 앱 테이블만 만들어요. Supabase 시스템 테이블·스키마를 지우지 않아요.
3. 검사된 seed CSV를 외래 키 순서에 맞춰 넣고, 기존 제품·성분 번호를 보존해요. J가 전달한 seed 최신본과 건수를 맞춰요.
4. 자동 생성 번호와 시퀀스를 점검하고 비회원 생성·화장대 추가·분석·기록 저장을 PostgreSQL에서 확인해요.
5. 로컬 앱을 **Transaction pooler**로도 실행해 똑같이 확인해요. 적재용 연결 성공만으로 Vercel 연결 검증을 대신하지 않아요.
6. 런타임에 쓸 별도 DB 역할을 M이 준비하고 테이블·시퀀스의 필요한 권한을 확인해요. 관리자 `postgres` 연결은 초기 설정용으로 구분해요. 사용자 역할을 바꾸면 pooler 사용자 형식과 새 비밀번호도 다시 검증해요.
7. 앱은 Supabase Data API를 쓰지 않으므로 **J와 함께 프로젝트 설정 → Data API의 사용 설정을 끄는 항목**을 확인해요. 끄기 전에 다른 앱이 사용하지 않는 프로젝트인지 확인해요. 프론트에서 DB를 직접 조회하도록 정책을 전면 개방하지 않아요.
8. 조직 Usage에서 실제 DB 크기를 확인해요. Free 한도 500MB는 로컬 SQLite 크기와 동일하다고 가정하지 않아요.

테이블 생성·seed 적재는 Vercel Build Command나 앱 시작 코드에 넣지 않아요. 앱 사용자를 구분하는 기존 백엔드 인증·조회 조건은 계속 유지해요. DB 역할이나 Data API 설정이 앱 내부의 사용자 권한 검사를 대신하지 않아요.

완료: 실제 Supabase에서 제품을 조회하고 새 사용자·기록을 저장할 수 있어요.

근거: [DB 연결과 풀러 제한](https://supabase.com/docs/guides/database/connecting-to-postgres), [Data API 비활성화](https://supabase.com/docs/guides/api/securing-your-api).

## 8. [M] Vercel에 J의 DB를 연결하고 배포해요

### 8-1. 프로젝트 설정

1. M의 Vercel 계정으로 로그인해요. 기존 앱 프로젝트가 있으면 그 프로젝트를 열어요. 새 프로젝트라면 [새 프로젝트](https://vercel.com/new)에서 GitHub 저장소를 Import해요.
2. **Root Directory**는 `main.py`가 있는 저장소 최상위로 정해요. `frontend/`만 선택하지 않아요.
3. FastAPI 진입점은 `main.py`의 `app`이에요. Vercel 감지·Python 버전·빌드 설정은 3장에서 검증한 구성을 써요.
4. Build Command에 `uvicorn --reload`, SQLite 재생성, seed 적재를 넣지 않아요. Output Directory는 정적 프론트 앱처럼 임의로 지정하지 않아요.
5. Production Branch는 팀이 검증한 배포 브랜치로 맞춰요. 기존 팀 정책은 main 기준이며 M이 팀 머지 절차를 지켜 준비해요. main·develop에 직접 커밋·푸시하지 않아요.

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

이번 수정은 안내서와 목차·연결 지도에만 반영했어요. 기존 원본의 Cloud Run·Cloud SQL·Python 3.11 기준과 실제 배포 코드는 아직 바꾸지 않았어요.

| 담당 | 다음 구현 단계에서 맞출 곳 |
|---|---|
| M | 공통규칙 0장·README·MVP 범위 S5의 배포 기준, 배포용 Python 버전, .env.example |
| M | 이 문서 3·7·8장의 실제 코드 상태·도구 실행 명령·DB 역할 |
| J | Supabase Free 프로젝트·연결 정보 전달·사용량 확인, seed 최신본 검사 |
| H + M | 공개 전 처리방침의 실제 문의처와 화면 표시 점검. 현재 코드는 예시 주소예요 |

## 변경 이력

| 날짜 | 내용 | 작성 |
|---|---|---|
| 2026-12-18 | 회원가입 전 준비·이메일 가입과 인증·GitHub 대안·Free 조직·프로젝트 생성·비밀번호 구분·가입 오류·완료 체크리스트를 상세히 추가 | M (AI 작성 보조) |
| 2026-12-18 | 사용자 결정에 따라 Supabase Free로 전환. J의 DB 생성·연결 정보 전달, M의 PostgreSQL 준비·Vercel 연결, 무료 한도·검증 절차로 교체 | M (AI 작성 보조) |
| 2026-12-18 | 이전 안내서에서 J의 DB 생성과 M의 Vercel 연결로 담당 분리 | M (AI 작성 보조) |
| 2026-12-18 | 초보자용 배포 안내서 최초 작성 | M (AI 작성 보조) |
