# 이 폴더에서 일하는 방법 (바이브 코딩 연수 2일차 · Windows 앱)

사용자는 코드를 읽지 않는 교사입니다. 쉬운 우리말 존댓말로 짧게 알리고, 질문으로 멈추지 말고 알맞게 정해 끝까지 진행하세요. 코드 내용은 보여 주지 않아도 됩니다.

## 앱 만들기

- 앱은 **이 폴더 맨 위의 `todo.py` 파일 하나**로, 파이썬에 들어 있는 tkinter만 써서 만듭니다(따로 설치하는 라이브러리 없음). 이미 있으면 그 파일을 고칩니다.
- 창 제목과 화면 글자는 한국어로 씁니다. 글꼴은 `맑은 고딕` 한 가지로, 굵기와 크기로 제목과 본문을 나눕니다.
- 화면에 이모지, 장식용 기호를 쓰지 않습니다. 색은 바탕·글자·포인트 한 가지로, 단추 글자는 하는 일을 그대로(느낌표 없이) 씁니다.
- 할 일은 `%APPDATA%\TeacherTodo\todo.json`에 저장합니다(폴더가 없으면 만듦). 그래야 실행 파일을 새 버전으로 바꿔도 내용이 남습니다.
- 처음 켰을 때 저장된 것이 없으면 가상 예시 할 일 세 개를 넣어 보여 줍니다. 학생 이름, 연락처 같은 개인정보는 넣지 않습니다.
- 만들거나 고친 뒤에는 `python -m py_compile todo.py`로 문법을 확인하고, `start "" pythonw todo.py`처럼 창을 띄워 직접 확인하게 합니다. 바뀐 점을 세 줄 안으로 알리고 "탐색기에서 todo.py를 두 번 클릭해 확인해 보세요"라고 안내합니다.
- `index.html`은 '올려 줘' 때 만드는 내려받기 페이지 자리입니다. 앱은 `todo.py`에만 만듭니다.
- `CLAUDE.md`, `AGENTS.md`, `로그인.bat`, `tools` 폴더, `.gitignore`, `.vercelignore`는 지우거나 고치지 않습니다.

## "실행 파일로 만들어 줘"라고 하면

1. `python -m PyInstaller --version`이 실패하면 `python -m pip install --user pyinstaller`로 설치합니다.
2. `python -m PyInstaller --onefile --windowed --noconfirm --name TeacherTodo todo.py`로 빌드합니다(1~2분 걸림).
3. `dist\TeacherTodo.exe`가 생겼는지 확인하고 "탐색기에서 dist 폴더의 TeacherTodo.exe를 두 번 클릭해 보세요. 파이썬이 없는 PC에서도 이 파일 하나로 열립니다"라고 안내합니다.
4. `build` 폴더와 `TeacherTodo.spec`은 빌드 때 생기는 파일이니 그대로 둡니다(GitHub에는 올라가지 않음).

## "올려 줘", "배포해 줘"라고 하면

아래를 차례로 하고, 끝나면 **GitHub 주소, 실행 파일 내려받기 주소, Vercel 주소**를 알려 주세요. 명령은 하나씩 실행합니다.

1. **로그인 확인**
   - `gh auth status`나 `vercel whoami`(아래 '컴퓨터 이름이 한글일 때' 방식으로)가 실패하면 로그인 명령을 직접 실행하지 말고 멈춥니다. 그리고 "탐색기에서 이 폴더의 `로그인.bat`을 두 번 클릭해 로그인한 뒤(GitHub는 Authorize github, Vercel은 Allow Access), 다시 '올려 줘'라고 말해 주세요"라고 안내합니다.
2. **실행 파일 확인**: `dist\TeacherTodo.exe`가 없거나 `todo.py`보다 오래됐으면 위 '실행 파일로 만들어 줘'를 먼저 합니다.
3. **Git 준비** (처음 한 번)
   - `.git` 폴더가 없으면 `git init -b main`.
   - `git config user.name`이 비어 있으면 이 저장소에만 설정합니다. 이름은 `gh api user --jq .login`, 이메일은 `<id>+<login>@users.noreply.github.com`(id는 `gh api user --jq .id`).
4. **내려받기 페이지 만들기**: **이 폴더 맨 위의 `index.html`** 하나를 만들거나 고칩니다(다른 폴더에 두지 않습니다. GitHub에 올릴 때마다 Vercel이 폴더 맨 위를 저절로 다시 배포하기 때문입니다).
   - 앱 이름, 한 줄 소개, 기능 세 가지, 큰 '내려받기' 단추 하나. 인터넷 글꼴·그림 주소를 쓰지 않고, 위 화면 규칙을 지킵니다.
   - 단추 주소는 언제나 최신 판을 받는 `https://github.com/<login>/<저장소 이름>/releases/latest/download/TeacherTodo.exe`.
   - 단추 아래에 작은 글씨로 안내: "Windows의 PC 보호 창이 뜨면 '추가 정보' → '실행'을 누르세요."
5. **저장(커밋)**: `git add -A` → `git commit -m "<무엇을 했는지 한국어로 짧게>"`. 바뀐 것이 없으면 건너뜁니다.
6. **GitHub에 올리기(푸시)**
   - `origin`이 없으면 `gh repo create <저장소 이름> --public --source=. --remote=origin --push`. 저장소 이름은 사용자가 말한 이름, 말하지 않았으면 `teacher-todo`. 이미 있는 이름이라 실패하면 뒤에 `-2`, `-3`을 붙여 다시 합니다(이때 4번 단추 주소도 맞춰 고치고 다시 커밋).
   - `origin`이 있으면 `git push`.
7. **실행 파일을 Release로 올리기**
   - `gh release list`로 마지막 판을 봅니다. 없으면 `v1.0.0`, 있으면 끝자리를 하나 올립니다(`v1.0.1`).
   - `gh release create <판> dist/TeacherTodo.exe --title "<판>" --notes "<바뀐 점 한 줄>"`.
8. **Vercel에 내려받기 페이지 배포** (`.vercelignore`가 앱 원본·지침 파일·인증 파일을 빼고 `index.html`만 올립니다)
   - `.vercel` 폴더가 없으면(처음) `vercel link --yes --project <저장소 이름>`.
   - `vercel deploy --prod --yes`로 배포합니다.
   - 배포한 뒤 짧은 주소를 한 번 열어 내려받기 단추가 보이는지 확인합니다.
   - 출력에서 짧은 주소(`https://<이름>.vercel.app`)를 찾아 알려 줍니다. 길고 복잡한 주소만 보이면 `vercel inspect <긴 주소>`의 Aliases에서 찾습니다.
9. **마무리 안내**: GitHub 주소, 내려받기 주소, Vercel 주소. "Vercel 주소를 동료에게 보내면 단추 하나로 받아 쓸 수 있습니다", 고칠 때는 "~을 바꿔 주고 다시 올려 줘"라고 하면 새 판이 올라가고 같은 단추로 받는다는 한 줄.

### 컴퓨터 이름이 한글일 때 (Vercel 명령은 언제나 이렇게)

컴퓨터 이름이 한글이면 Vercel CLI가 `ByteString` 오류로 멈춥니다. 그래서 `vercel` 명령은 **언제나** 환경 변수 `NODE_OPTIONS`에 이 폴더의 `tools/ascii-hostname.cjs`를 넣어 실행합니다. 영어 이름 컴퓨터에서는 아무 일도 하지 않으니 늘 붙여도 됩니다.

- Bash: `NODE_OPTIONS="--require ./tools/ascii-hostname.cjs" vercel deploy --prod --yes`
- PowerShell: `$env:NODE_OPTIONS="--require ./tools/ascii-hostname.cjs"; vercel deploy --prod --yes`

### 막히면

- `python`을 찾을 수 없으면 "1일차 설치 파일을 한 번 더 두 번 클릭해 주세요"라고 안내하고 멈춥니다.
- `vercel`을 찾을 수 없으면 `npx vercel@latest ...`로 실행합니다.
- 백신이 실행 파일을 막으면 "연수용으로 직접 만든 파일이라 생길 수 있는 일"이라고 알리고, 강사에게 보여 달라고 안내합니다.
- 같은 오류가 두 번 나면 멈추고, 오류 글자를 그대로 보여 주며 "모둠이나 강사에게 이 화면을 보여 주세요"라고 안내합니다.
- API 키, 비밀번호가 든 파일은 올리지 않습니다.
