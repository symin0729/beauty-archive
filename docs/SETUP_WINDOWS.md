# Windows 작업 환경 설정 가이드

처음 한 번만 하면 되는 설정(1~5)과, 매일 반복하는 작업(6)으로 나뉩니다.
명령어는 모두 **PowerShell**에 한 줄씩 붙여 넣어 실행하세요. (시작 메뉴 → "PowerShell" 검색)

> 시작 전 확인: 저장소 주인(symin0729)에게 GitHub 아이디를 알려주고 **협업자(Collaborator) 초대**를 받아 수락해야 푸시할 수 있습니다.

---

## 1. git · gh 설치

이미 설치돼 있는지 먼저 확인합니다. 버전이 나오면 설치된 것이니 건너뛰세요.

```powershell
git --version
gh --version
```

없으면 설치합니다.

```powershell
winget install --id Git.Git -e --source winget
winget install --id GitHub.cli -e --source winget
```

**설치 후 PowerShell 창을 닫고 새로 여세요.** (새 창이어야 `git`, `gh` 명령이 인식됩니다)

## 2. 내 정보 등록 (한 번만)

커밋에 표시될 이름과 이메일입니다. 따옴표 안을 본인 것으로 바꾸세요.

```powershell
git config --global user.name "내GitHub아이디"
git config --global user.email "내GitHub이메일"
git config --global core.quotepath false
```

마지막 줄은 한글 파일 이름이 깨져 보이지 않게 하는 설정입니다.

## 3. GitHub 로그인

```powershell
gh auth login
```

물어보는 항목은 다음처럼 고르세요 (화살표로 이동, Enter로 선택).

| 질문 | 선택 |
|---|---|
| Where do you use GitHub? | GitHub.com |
| Preferred protocol for Git operations? | HTTPS |
| Authenticate Git with your GitHub credentials? | Yes |
| How would you like to authenticate? | Login with a web browser |

화면에 나온 8자리 코드를 복사 → Enter → 열린 브라우저에 코드 입력 → 승인.
확인:

```powershell
gh auth status
```

`Logged in to github.com` 이 보이면 성공입니다.

## 4. 저장소 가져오기 (클론, 한 번만)

문서 폴더에 받는 예시입니다.

```powershell
cd $HOME\Documents
gh repo clone symin0729/beauty-archive
cd beauty-archive
```

이후 작업은 항상 이 `beauty-archive` 폴더 안에서 합니다.

## 5. 내 브랜치로 이동 + 충돌 기록 켜기 (한 번만)

브랜치 이름은 `feature/work_이니셜` 입니다. (예: H → `feature/work_H`)

**내 브랜치가 GitHub에 이미 있는 경우** (현재 work_H, work_J, work_M 존재):

```powershell
git switch feature/work_H
```

**내 브랜치가 아직 없는 경우** (새 팀원):

```powershell
git fetch origin
git switch -c feature/work_K origin/develop
git push -u origin feature/work_K
```

그다음 develop 최신본을 받고, 충돌 자동 기록을 켭니다.

```powershell
git pull origin develop
git config core.hooksPath .githooks
```

> `core.hooksPath` 설정은 GitHub에 올라가지 않는 **내 컴퓨터 전용 설정**이라 각자 한 번씩 해야 합니다.
> 이후 병합 충돌을 해결하고 커밋하면 저장소 맨 위 `충돌이력.md`에 자동으로 기록됩니다.

설정 확인 (아래처럼 나오면 완료):

```powershell
git branch --show-current     # feature/work_이니셜
git config core.hooksPath     # .githooks
```

---

## 6. 매일 작업 순서

```powershell
cd $HOME\Documents\beauty-archive
git branch --show-current
```

1. **내 브랜치인지 확인** — `feature/work_이니셜` 이 아니면 `git switch feature/work_이니셜`
2. **작업 시작 전 최신본 받기**
   ```powershell
   git pull origin develop
   ```
3. 작업하기
4. **저장(커밋)하고 올리기(푸시)**
   ```powershell
   git add .
   git commit -m "무엇을 했는지 한 줄로"
   git push
   ```
5. **develop에 합치고 싶을 때 PR 만들기**
   ```powershell
   gh pr create --base develop
   ```

### 하지 말아야 할 것

- `main`, `develop` 브랜치에서 직접 커밋·푸시하지 않기
- `git reset`, `git checkout -- 파일`, `git stash drop` 등 작업을 지우는 명령 쓰지 않기
- 엑셀·한글·PPT 파일을 연 채로 `pull` 하지 않기 (파일 잠김 오류가 납니다. 닫고 다시 실행)

### 충돌이 났을 때

`git pull` 후 `CONFLICT` 라는 글자가 보이면 충돌입니다.

```powershell
git status
```

`both modified` 로 표시된 파일을 열어 `<<<<<<<`, `=======`, `>>>>>>>` 표시 사이에서 남길 내용을 정리하고 표시 줄은 지웁니다. 그다음:

```powershell
git add .
git commit --no-edit
git push
```

커밋할 때 저장소 맨 위 `충돌이력.md`에 날짜·작업자·파일·충돌 내용·해결 방법·확인필요가 자동으로 기록됩니다.
같은 파일을 이미 직접(또는 AI가) 기록했다면 중복으로 쓰지 않습니다.
