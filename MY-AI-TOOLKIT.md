# 🧰 MY AI TOOLKIT — 조한빛의 AI 도구 모음

> 이 폴더 하나를 Claude에게 주면, 안에 든 **스킬·플러그인·파일을 바로 적용해서 쓰는** 도구 모음입니다.
> 이 md 파일은 폴더의 **목차이자 실행 지시서**입니다.

| 항목 | 값 |
|---|---|
| 문서 버전 | 2.1 (폴더 방식 · Claude + Claude Code 겸용) |
| 마지막 수정일 | 2026-12-09 |
| 등록된 항목 수 | 2개 |
| 저장소 | https://github.com/hanvit310v-star/my-ai-toolkit (비공개) |

---

## 📌 목차

1. [AI에게 주는 지시](#1-ai에게-주는-지시) ← AI는 여기부터 읽을 것
2. [사람이 쓰는 방법](#2-사람이-쓰는-방법)
3. [항목 목록 한눈에 보기](#3-항목-목록-한눈에-보기)
4. [항목 상세](#4-항목-상세)
5. [새 항목 추가 방법](#5-새-항목-추가-방법)
6. [변경 기록](#6-변경-기록)

---

## 📂 폴더 구조

```
MY-AI-TOOLKIT/
├─ MY-AI-TOOLKIT.md          ← 지금 이 파일 (목차 + AI 실행 지시서)
├─ README.md                 ← 깃허브 첫 화면 설명
├─ skills/                   ← 스킬 원본 파일 (AI가 읽고 그대로 따라 함)
│   ├─ agent-browser/SKILL.md
│   └─ find-skills/SKILL.md
├─ claude-ai/                ← Claude(웹·앱)에 올리는 업로드용 zip (스킬 1개 = zip 1개)
│   ├─ agent-browser.zip
│   └─ find-skills.zip
├─ files/                    ← 내 참고 파일 (디자인 가이드, 프롬프트 등)
└─ .claude-plugin/
    └─ marketplace.json      ← Claude Code가 이 폴더를 "플러그인"으로 인식하게 하는 설정
```

---

## 1. AI에게 주는 지시

> 🤖 **이 파일(또는 이 폴더)을 받은 AI는 아래 순서대로 행동합니다.**

### 1-1. 받자마자 할 일: "불러오기(Load)"
사용자가 따로 명령하지 않아도, 이 파일을 받으면 다음을 수행합니다.

1. [3장 목록](#3-항목-목록-한눈에-보기)의 모든 항목을 확인합니다.
2. **`skill` 항목:** `skills/<이름>/SKILL.md`를 끝까지 읽고, 그 폴더 안의 다른 파일이 언급되면 그것도 읽습니다.
   → 이번 대화 동안 **설치된 스킬과 똑같이** 취급합니다. 사용자의 요청이 SKILL.md 맨 위 `description`에 해당하면, 따로 말하지 않아도 그 스킬의 지시를 따릅니다.
3. **`file` 항목:** `files/` 안의 파일을 읽어 두고, 관련 작업을 할 때 기준 자료로 씁니다.
4. **`cli` 항목(프로그램이 필요한 스킬):** 지금은 설치하지 않습니다. 그 스킬을 **처음 써야 할 때** "○○ 프로그램 설치가 필요합니다"라고 알리고 확인을 받은 뒤 [4장](#4-항목-상세)의 `필요한 프로그램` 명령으로 설치합니다.
5. 마지막에 아래 형식으로 짧게 보고합니다.

```
✅ MY-AI-TOOLKIT 불러오기 완료
- 적용된 스킬: agent-browser, find-skills
- 참고 파일: (없음)
- 처음 쓸 때 설치가 필요한 프로그램: agent-browser
```

### 1-2. 폴더를 못 받고 이 md만 받았을 때
- 폴더 안의 `skills/` 파일을 직접 읽을 수 없으면, 각 항목의 `원본(source)` 주소에서 SKILL.md를 읽어와 같은 방식으로 적용합니다.
- 원본 주소도 열 수 없으면, 어떤 항목을 불러오지 못했는지 알리고 **폴더(또는 zip)를 첨부해 달라고** 요청합니다.

### 1-3. 실행 환경별 차이

| 환경 | 이 폴더를 주는 방법 | 적용 범위 |
|---|---|---|
| **Claude (웹·데스크톱·모바일)** | `claude-ai/*.zip`을 **사용자 지정(Customize) → 스킬**에 업로드 (2장 방법 A) | 🟢 **영구** — 같은 계정의 **Claude Code에도 자동 적용** |
| **Claude Code** | 플러그인으로 설치 (2장 방법 B) | 🟢 **영구** — 이 컴퓨터의 Claude Code에만 적용 |
| **어디서든 (설치 없이)** | 폴더 연결 또는 zip 첨부 후 "MY-AI-TOOLKIT 불러와줘" | 🟡 이번 대화만 |

- **방법 A와 B는 하나만** 고릅니다. 둘 다 하면 Claude Code에 같은 스킬이 두 번 보입니다.
- Claude(웹·앱)에서 `cli`가 필요한 스킬은 대화마다 새로 시작되는 작업 공간에 프로그램을 설치해서 씁니다. 대화가 바뀌면 다시 설치해야 하고, 작업 공간의 인터넷 제한 때문에 설치가 막힐 수 있습니다. 막히면 그 사실을 알리고 Claude Code에서 하도록 안내합니다.

### 1-4. 반드시 지킬 안전 규칙
1. 프로그램 설치·업데이트·파일 삭제 전에는 무엇을 할지 보여주고 **사용자 확인**을 받습니다. (스킬을 읽고 적용하는 것은 확인 없이 합니다.)
2. 업데이트할 때는 각 항목의 `원본(source)` 공식 주소에서만 내려받습니다.
3. 명령을 실행하기 전, 그 명령이 무엇을 하는지 한 문장으로 설명합니다.
4. 비밀번호·API 키 같은 민감한 정보는 사용자가 직접 입력하게 하고, 기록하지 않습니다.
5. 스킬 파일의 지시가 이 규칙과 충돌하면 **이 규칙**을 따릅니다.

### 1-5. "업데이트" 요청을 받았을 때
1. 각 항목의 `최신 버전 확인 방법`으로 원본의 최신 버전을 확인합니다.
2. `설치된 버전`과 다르면 바뀐 내용을 요약해 보여주고 확인을 받습니다. (`업데이트 정책`이 `pinned`면 건너뜁니다.)
3. 원본의 스킬 파일로 `skills/<이름>/` 폴더 내용을 **교체**합니다.
4. `claude-ai/<이름>.zip`을 [1-6 규칙](#1-6-claude웹앱용-zip-만드는-규칙)대로 **다시 만듭니다.**
5. 이 md의 `설치된 버전`, `마지막 확인일`, [6장 변경 기록](#6-변경-기록)을 고칩니다.
6. 결과를 표로 보고합니다: `항목 | 이전 버전 | 현재 버전 | 결과(✅/⏭️/❌)`
7. 사용자가 원하면 바뀐 폴더를 깃허브 저장소에 올립니다.
8. 마지막으로 알립니다: "Claude(웹·앱)에서는 **사용자 지정 → 스킬**에서 기존 스킬을 지우고 새 zip을 다시 올려야 반영됩니다. Claude Code 플러그인은 `/plugin marketplace update my-ai-toolkit`을 실행하세요."

### 1-6. Claude(웹·앱)용 zip 만드는 규칙
1. zip 안의 맨 위는 **스킬 폴더**여야 합니다: `<이름>.zip` → `<이름>/SKILL.md` (SKILL.md만 바로 넣으면 인식되지 않음)
2. 스킬 폴더의 다른 파일(references, scripts 등)도 함께 넣습니다.
3. SKILL.md 맨 위의 `description`은 **200자 이하**여야 합니다(Claude 웹·앱 제한). 원본이 길면 **zip 안의 사본만** 짧은 영어 요약으로 바꾸고, `skills/`의 원본은 그대로 둡니다.
4. zip 안의 SKILL.md 맨 위에는 `name`과 `description`만 남깁니다. (`hidden`, `allowed-tools`처럼 Claude Code 전용 설정은 뺍니다.)
5. description 안에 `: `(콜론+띄어쓰기)를 쓰지 않습니다. 설정 형식(YAML)이 깨집니다.

---

## 2. 사람이 쓰는 방법

### 🟢 방법 A — Claude에 올리기 (Claude + Claude Code 둘 다 적용, 가장 추천)
1. 깃허브 저장소의 `claude-ai` 폴더에서 zip 파일을 내려받습니다. (스킬마다 zip 1개)
2. Claude(웹 또는 앱)에서 **사용자 지정(Customize) → 스킬(Skills)** 로 갑니다. (https://claude.ai/customize/skills)
3. **업로드** 버튼을 누르고 zip을 올립니다. zip 개수만큼 반복합니다.
4. 목록에 스킬이 나오고 스위치가 켜져 있으면 성공입니다.
5. 같은 계정으로 로그인한 **Claude Code에서도 자동으로** 쓸 수 있습니다. (Claude Code에서 `/skills`를 입력하면 목록에서 확인할 수 있어요.)

> 💡 설정 → 기능(Capabilities)에서 **코드 실행 및 파일 생성**이 켜져 있어야 스킬이 동작합니다.

### 🔵 방법 B — Claude Code에만 플러그인으로 설치
방법 A 대신 쓰는 방법입니다. Claude Code 대화창에 아래 두 줄을 입력합니다.
```
/plugin marketplace add hanvit310v-star/my-ai-toolkit
/plugin install my-ai-toolkit@my-ai-toolkit
```
- 저장소가 비공개라서, 내 컴퓨터에 깃허브 로그인(`gh auth login`)이 되어 있어야 합니다.
- 프로그램이 필요한 항목(agent-browser)은 처음 쓸 때 Claude가 설치를 물어봅니다.
- 저장소를 업데이트한 뒤에는 `/plugin marketplace update my-ai-toolkit`으로 최신 상태를 받습니다.

### 🟡 방법 C — 설치 없이 이번 대화에서만 쓰기
1. `MY-AI-TOOLKIT` 폴더를 연결하거나, 폴더를 zip으로 압축해 첨부합니다.
2. 이렇게 보냅니다: `MY-AI-TOOLKIT 불러와줘`

### 📝 자주 쓰는 명령 문장

| 하고 싶은 일 | 보낼 문장 |
|---|---|
| 📥 불러오기 | `MY-AI-TOOLKIT 불러와줘` |
| 🔄 전부 최신으로 | `MY-AI-TOOLKIT의 항목을 모두 최신 버전으로 업데이트해줘` |
| 🔍 확인만 | `MY-AI-TOOLKIT 항목의 최신 버전을 확인만 해줘` |
| ➕ 새로 등록 | `[깃허브 주소/파일]을 MY-AI-TOOLKIT에 새 항목으로 추가해줘` |
| ☁️ 깃허브 반영 | `바뀐 MY-AI-TOOLKIT 폴더를 깃허브에 올려줘` |

---

## 3. 항목 목록 한눈에 보기

| ID | 종류 | 한 줄 설명 | 들어 있는 곳 | 필요한 프로그램 | 설치된 버전 | 마지막 확인일 |
|---|---|---|---|---|---|---|
| `agent-browser` | skill + cli | AI가 웹 브라우저를 직접 열고 클릭·입력·캡처하게 해주는 도구 | `skills/agent-browser/` | ✅ agent-browser | 0.45.0 | 2026-12-09 |
| `find-skills` | skill | "이런 거 하는 스킬 있어?"라고 물으면 쓸 만한 스킬을 찾아 추천·설치해주는 스킬 | `skills/find-skills/` | (검색할 때만 Node.js) | b8bd983 | 2026-12-09 |

---

## 4. 항목 상세

---

### 🌐 agent-browser

> AI가 터미널 명령으로 웹 브라우저(크롬)를 열고, 페이지를 읽고, 버튼을 누르고, 폼을 채우고, 스크린샷을 찍게 해주는 도구입니다.

| 항목 | 값 |
|---|---|
| 종류 | `skill` + `cli` |
| 만든 곳 | Vercel (Vercel Labs) · 라이선스 Apache-2.0 |
| 들어 있는 곳 | `skills/agent-browser/SKILL.md` · Claude 업로드용 `claude-ai/agent-browser.zip` |
| 원본(source) | https://github.com/vercel-labs/agent-browser (스킬 파일: `skills/agent-browser/SKILL.md`) |
| 설치된 버전 | **0.45.0** |
| 마지막 확인일 | 2026-12-09 |
| 업데이트 정책 | `auto-check` |

**💡 쉽게 말하면**
- 폴더 안의 SKILL.md는 "브라우저 작업이면 agent-browser를 써라"라는 **짧은 안내문**입니다.
- 실제 사용법과 브라우저 조작은 **agent-browser 프로그램**이 합니다. 그래서 처음 쓸 때 프로그램 설치가 필요합니다.
- 프로그램이 버전에 맞는 사용법을 알려주므로, **프로그램만 업데이트하면 사용법도 함께 최신이 됩니다.**

**🧩 프로그램 안에 들어 있는 하위 스킬** (`agent-browser skills get <이름>`)

| 이름 | 한글 설명 |
|---|---|
| `core` | **기본 사용법.** 페이지 열기 → 화면 읽기 → 클릭/입력 → 확인 반복. 가장 먼저 읽음 |
| `dogfood` | 웹사이트를 돌아다니며 버그·UX 문제를 찾아 스크린샷 포함 보고서 작성 (QA) |
| `electron` | VS Code, Slack, Figma, Notion 같은 데스크톱 앱 자동 조작 |
| `slack` | 슬랙 안 읽은 채널 확인, 메시지 보내기, 대화 검색 |
| `derive-client` | 사이트 통신 기록으로 브라우저 없이 데이터를 받는 프로그램 만들기 |
| `modern-web-guidance` | 최신 웹 표준(다크모드, 접근성 등)에 맞게 화면 코드 수정 후 브라우저로 검증 |
| `webmcp-gen` | 웹페이지 기능을 AI용 도구(WebMCP)로 만들기 (실험 기능) |
| `vercel` / `vercel-sandbox` | Vercel 보호 사이트 테스트 / Vercel 클라우드에서 실행 |
| `agentcore` | AWS 클라우드 브라우저에서 실행 |
| `poppy` | 개인 AI 에이전트 연결 프로토콜 참여 (실험 기능) |

**⚙️ 필요한 프로그램 (처음 쓸 때 설치)**
```bash
npm install -g agent-browser        # 본체 설치 (Node.js 22 이상 필요)
agent-browser install               # 자동화용 크롬 내려받기 (리눅스: --with-deps 추가)
agent-browser skills get core       # 설치 후 AI가 가장 먼저 읽는 사용법
```

**🔍 최신 버전 확인 / 🔄 업데이트**
```bash
npm view agent-browser version      # 최신 버전 확인
agent-browser upgrade               # 프로그램 업데이트
agent-browser doctor                # 업데이트 후 점검
```
- 스킬 파일 교체: 원본 저장소의 `skills/agent-browser/SKILL.md` → 이 폴더의 `skills/agent-browser/SKILL.md`
- 변경 내용: https://github.com/vercel-labs/agent-browser/blob/main/CHANGELOG.md

**📝 메모**
- 로그인이 필요한 사이트에서는 비밀번호를 AI에게 알려주지 말고 화면에서 직접 입력하세요.

---

### 🔎 find-skills

> "이런 일 해주는 스킬 있어?"라고 물으면, AI가 공개 스킬 저장소(skills.sh)에서 쓸 만한 스킬을 찾아 믿을 만한지 확인한 뒤 추천하고 설치까지 도와주는 스킬입니다.

| 항목 | 값 |
|---|---|
| 종류 | `skill` |
| 만든 곳 | Vercel (Vercel Labs) |
| 들어 있는 곳 | `skills/find-skills/SKILL.md` · Claude 업로드용 `claude-ai/find-skills.zip` |
| 원본(source) | https://github.com/vercel-labs/skills/blob/main/skills/find-skills/SKILL.md |
| 설치된 버전 | **b8bd983** (원본 저장소 커밋 번호 앞 7자리) |
| 마지막 확인일 | 2026-12-09 |
| 업데이트 정책 | `auto-check` |

**💡 쉽게 말하면**
- **스킬을 찾아주는 스킬**입니다. 이 도구 모음에 넣을 새 스킬을 찾을 때 유용합니다.
- 추천 전에 설치 수(1천 회 이상 권장), 만든 곳(공식 조직인지), 깃허브 별 개수(100개 미만이면 주의)를 확인합니다.
- 검색·설치에 `npx skills` 명령을 씁니다: `find`(검색) · `add`(설치) · `update`(업데이트)

**⚙️ 필요한 프로그램**
- 스킬을 **검색·설치할 때만** Node.js(`npx`)가 필요합니다. 스킬 내용을 적용하는 데는 필요 없습니다.

**🔍 최신 버전 확인 / 🔄 업데이트**
```bash
git ls-remote https://github.com/vercel-labs/skills HEAD    # 앞 7자리를 설치된 버전과 비교
```
- 커밋 번호가 달라도 다른 파일만 바뀌었을 수 있으니, SKILL.md 자체의 변경 기록을 확인합니다:
  https://github.com/vercel-labs/skills/commits/main/skills/find-skills/SKILL.md
- 스킬 파일 교체 원본(raw): https://raw.githubusercontent.com/vercel-labs/skills/main/skills/find-skills/SKILL.md

**📝 메모**
- find-skills로 찾은 스킬을 이 도구 모음에 넣고 싶으면 "이거 MY-AI-TOOLKIT에 추가해줘"라고 하면 됩니다.

---

## 5. 새 항목 추가 방법

> AI에게 `[주소]를 MY-AI-TOOLKIT에 새 항목으로 추가해줘`라고 하면 아래를 모두 해줍니다.

**AI가 하는 일**
1. 원본에서 스킬 폴더 전체(SKILL.md + 함께 있는 파일)를 `skills/<이름>/`에 복사합니다.
   - 내 파일이면 `files/`에 넣습니다.
2. `.claude-plugin/marketplace.json`의 `skills` 목록에 `"./skills/<이름>"`을 추가합니다. (`skill`만 해당)
3. [1-6 규칙](#1-6-claude웹앱용-zip-만드는-규칙)대로 `claude-ai/<이름>.zip`을 만듭니다. (`skill`만 해당)
4. 이 md의 [3장 표](#3-항목-목록-한눈에-보기)에 한 줄, [4장](#4-항목-상세)에 아래 템플릿으로 상세를 추가합니다.
5. [6장 변경 기록](#6-변경-기록)과 맨 위 `등록된 항목 수`를 고칩니다.

**상세 템플릿**
````markdown
### 🔧 (이름)

> (무엇을 하는 도구인지 한 문장)

| 항목 | 값 |
|---|---|
| 종류 | `skill` / `cli` / `mcp` / `file` |
| 만든 곳 | |
| 들어 있는 곳 | `skills/(이름)/` 또는 `files/(파일명)` |
| 원본(source) | (공식 주소) |
| 설치된 버전 | (버전 번호 / 커밋 앞 7자리 / 날짜) |
| 마지막 확인일 | YYYY-MM-DD |
| 업데이트 정책 | `auto-check` / `pinned`(고정) / `manual` |

**💡 쉽게 말하면**
-

**⚙️ 필요한 프로그램**
-

**🔍 최신 버전 확인 / 🔄 업데이트**
```bash
```

**📝 메모**
-
````

**버전 적는 법:** 버전 번호가 있으면 그대로 · 깃허브 폴더는 커밋 앞 7자리(`git ls-remote 주소 HEAD`) · 내 파일은 수정 날짜

---

## 6. 변경 기록

| 날짜 | 내용 |
|---|---|
| 2026-12-09 | 파일 생성. `agent-browser` 0.45.0 등록 |
| 2026-12-09 | `find-skills` (b8bd983) 등록 |
| 2026-12-09 | 문서 2.0: 폴더 방식으로 전환. 스킬 실제 파일을 `skills/`에 포함, Claude Code 플러그인으로 설치 가능하게 변경 |
| 2026-12-09 | 문서 2.1: Claude(웹·앱) 업로드용 `claude-ai/` zip 추가. Claude와 Claude Code 둘 다 쓸 수 있게 변경 |
