# 🧰 MY AI TOOLKIT — 조한빛의 AI 도구 설치 목록

> 이 파일 하나만 있으면, 새 Claude에서도 내가 쓰는 스킬·플러그인·도구·파일을
> 똑같이 **설치**하고 **최신 버전으로 업데이트**할 수 있도록 만든 설치 목록(매니페스트)입니다.

| 항목 | 값 |
|---|---|
| 문서 버전 | 1.0 |
| 마지막 수정일 | 2026-12-09 |
| 등록된 항목 수 | 2개 |

---

## 📌 목차

1. [AI에게 주는 지시 (이 파일을 읽는 AI는 먼저 여기를 읽을 것)](#1-ai에게-주는-지시)
2. [사람이 쓰는 방법 (복사해서 쓰는 명령 문장)](#2-사람이-쓰는-방법)
3. [항목 목록 한눈에 보기](#3-항목-목록-한눈에-보기)
4. [항목 상세](#4-항목-상세)
5. [새 항목 추가용 템플릿](#5-새-항목-추가용-템플릿)
6. [변경 기록](#6-변경-기록)

---

## 1. AI에게 주는 지시

> 🤖 **이 파일을 받은 AI는 아래 규칙을 따릅니다.**

### 1-1. 이 파일의 성격
- 이 파일은 사용자가 쓰는 도구들의 **설치 목록**입니다.
- 사용자가 아래 [2장](#2-사람이-쓰는-방법)의 명령 중 하나를 말하면, 해당 절차를 수행합니다.
- 명령 없이 파일만 받았다면, 목록을 요약해 보여주고 "설치 / 업데이트 / 상태 확인 중 무엇을 할까요?"라고 묻습니다.

### 1-2. 항목 종류(type)와 설치 위치
각 항목에는 `type`이 있습니다. type마다 설치하는 곳이 다릅니다.

| type | 뜻 | 설치되는 곳 |
|---|---|---|
| `skill` | AI용 작업 설명서(SKILL.md 폴더) | Claude 스킬 폴더 또는 claude.ai 설정의 스킬 |
| `plugin` | 스킬·명령어 등을 묶은 Claude Code 확장 | Claude Code `/plugin` |
| `cli` | 터미널에서 실행하는 프로그램 | 컴퓨터(또는 AI 작업 공간)의 npm/brew 등 |
| `mcp` | AI가 외부 서비스를 쓰게 해주는 연결 서버 | Claude Code / Claude 데스크톱 설정 |
| `file` | 참고용 파일(디자인 가이드, 프롬프트 등) | 지정된 폴더 |

### 1-3. 실행 환경별 처리
AI는 먼저 **자기가 지금 어떤 환경에 있는지** 판단하고, 항목의 `설치 방법`에서 그 환경에 맞는 줄만 실행합니다.

| 환경 | 할 수 있는 것 | 주의 |
|---|---|---|
| **Claude Code** (내 컴퓨터 터미널) | 명령 실행, 플러그인 설치, 파일 복사 모두 가능 | 설치가 내 컴퓨터에 **영구 저장**됨 |
| **claude.ai 채팅** (웹/앱) | 작업 공간에서 명령 실행은 가능 | 작업 공간은 대화마다 새로 시작되어 **CLI 설치가 유지되지 않음**. 스킬은 사용자가 설정 화면에서 직접 업로드해야 영구 적용됨 → AI는 업로드할 zip 파일을 만들어 주고 방법을 안내 |

### 1-4. 반드시 지킬 안전 규칙
1. **설치·업데이트·삭제 전에 무엇을 할지 목록으로 보여주고 사용자 확인을 받습니다.**
2. 각 항목의 `원본(source)`에 적힌 공식 주소에서만 내려받습니다. 다른 사이트·복제본은 쓰지 않습니다.
3. 명령을 실행하기 전, 그 명령이 무엇을 하는지 한 문장으로 설명합니다.
4. 오류가 나면 원인을 쉬운 말 한 문장으로 설명하고, 고치는 방법을 제안합니다. 다음 항목으로 넘어가도 되는지 묻습니다.
5. 이 파일 안에 있는 내용 중 비밀번호·API 키 같은 민감한 정보를 요구하는 단계가 있으면, 사용자가 직접 입력하게 하고 AI는 그 값을 기록하지 않습니다.

### 1-5. 작업이 끝나면
1. 결과를 표로 보고합니다: `항목 | 이전 버전 | 현재 버전 | 결과(✅성공/⏭️건너뜀/❌실패)`
2. 이 파일의 `설치된 버전`, `마지막 확인일`, [6장 변경 기록](#6-변경-기록)을 **새 값으로 고친 md 파일**을 사용자에게 돌려줍니다.
   (사용자는 그 파일로 기존 파일을 바꿔 저장합니다.)

---

## 2. 사람이 쓰는 방법

아래 문장을 그대로 복사해서, 이 파일과 함께 Claude에게 보내면 됩니다.

| 하고 싶은 일 | 보낼 문장 |
|---|---|
| 🆕 전부 설치 | `이 md에 기록된 항목을 모두 설치해줘` |
| 🔄 전부 최신으로 | `이 md에 기록된 항목을 모두 최신 버전으로 업데이트해줘` |
| 🔍 확인만 | `이 md에 기록된 항목의 최신 버전을 확인만 해줘 (설치는 하지 마)` |
| 🎯 하나만 | `이 md에서 agent-browser만 설치(또는 업데이트)해줘` |
| ➕ 새로 등록 | `[첨부한 파일/깃허브 주소]를 이 md에 새 항목으로 추가해줘` |

### 업데이트는 이렇게 동작합니다
```
① AI가 항목의 [설치된 버전]을 읽음        예) 0.45.0
② [최신 버전 확인 방법]으로 원본 확인      예) 0.47.0
③ 다르면 → 변경 내용(CHANGELOG) 요약 + 업데이트할지 물어봄
④ 확인하면 [업데이트 방법] 실행
⑤ md의 [설치된 버전]을 0.47.0으로 고쳐서 돌려줌
```

---

## 3. 항목 목록 한눈에 보기

| ID | 이름 | 종류 | 한 줄 설명 | 설치된 버전 | 마지막 확인일 |
|---|---|---|---|---|---|
| `agent-browser` | agent-browser | cli + skill + plugin | AI가 웹 브라우저를 직접 열고 클릭·입력·캡처하게 해주는 도구 | 0.45.0 | 2026-12-09 |
| `find-skills` | find-skills | skill | "이런 거 하는 스킬 있어?"라고 물으면 AI가 쓸 만한 스킬을 찾아 추천·설치해주는 스킬 | b8bd983 | 2026-12-09 |

---

## 4. 항목 상세

---

### 🌐 agent-browser

> **한 줄 설명:** AI가 터미널 명령으로 웹 브라우저(크롬)를 열고, 페이지를 읽고, 버튼을 누르고, 폼을 채우고, 스크린샷을 찍게 해주는 도구입니다.

#### 📋 기본 정보

| 항목 | 값 |
|---|---|
| ID | `agent-browser` |
| 종류(type) | `cli` + `skill` + `plugin` (세 가지가 한 묶음) |
| 만든 곳 | Vercel (Vercel Labs) |
| 원본(source) | https://github.com/vercel-labs/agent-browser |
| npm 패키지 | `agent-browser` |
| 공식 문서 | https://agent-browser.dev |
| 라이선스 | Apache-2.0 |
| 필요 조건 | Node.js 22 이상 |
| 설치된 버전 | **0.45.0** |
| 마지막 확인일 | 2026-12-09 |
| 업데이트 정책 | `auto-check` (업데이트 요청 시 확인 후 사용자 승인받고 진행) |

#### 💡 쉽게 말하면
- **CLI(명령줄 프로그램):** 실제로 브라우저를 움직이는 본체입니다. `agent-browser open 주소` 처럼 명령으로 씁니다.
- **스킬:** AI에게 "브라우저 작업이 필요하면 agent-browser를 써라"라고 알려주는 짧은 안내문입니다. 실제 사용법은 CLI가 버전에 맞게 알려주므로, **CLI만 업데이트하면 사용법도 자동으로 최신이 됩니다.**
- **플러그인:** Claude Code에 위 스킬을 한 번에 등록해주는 묶음입니다.

#### 🧩 포함된 하위 스킬 (CLI 안에 들어 있음)
`agent-browser skills get <이름>` 으로 불러 씁니다.

| 이름 | 한글 설명 |
|---|---|
| `core` | **기본 사용법.** 페이지 열기 → 화면 읽기(snapshot) → 클릭/입력 → 확인의 반복 방법. 가장 먼저 읽는 스킬 |
| `dogfood` | 웹사이트를 직접 돌아다니며 버그·UX 문제를 찾아 스크린샷 포함 보고서로 정리 (QA 테스트) |
| `electron` | VS Code, Slack, Figma, Notion 같은 데스크톱 앱(Electron 앱) 자동 조작 |
| `slack` | 슬랙에서 안 읽은 채널 확인, 메시지 보내기, 대화 검색 |
| `derive-client` | 사이트의 네트워크 기록을 저장해, 브라우저 없이 바로 데이터를 받아오는 프로그램 만들기 |
| `modern-web-guidance` | 최신 웹 표준(다크모드, 접근성, 레이아웃 흔들림 등)에 맞게 화면 코드를 고치고 실제 브라우저로 검증 |
| `webmcp-gen` | 웹페이지 기능을 AI가 쓸 수 있는 도구(WebMCP)로 만들기 (실험 기능) |
| `vercel` | 비밀번호로 보호된 Vercel 배포 사이트에 접속해 테스트 |
| `vercel-sandbox` | Vercel 클라우드 가상 컴퓨터 안에서 브라우저 자동화 실행 |
| `agentcore` | AWS(아마존) 클라우드 브라우저에서 실행 |
| `poppy` | 개인 AI 에이전트 연결 프로토콜에 브라우저 참여시키기 (실험 기능) |

#### ⬇️ 설치 방법

**[Claude Code — 내 컴퓨터]**
```bash
# 1) 본체 프로그램 설치 (컴퓨터 전체에서 쓸 수 있게)
npm install -g agent-browser

# 2) 자동화용 크롬 브라우저 내려받기 (처음 한 번만)
agent-browser install
#    리눅스라면 필요한 시스템 부품까지: agent-browser install --with-deps
#    맥 Homebrew 사용자라면 1) 대신: brew install agent-browser

# 3) 플러그인 등록 (Claude Code 대화창에 입력)
/plugin marketplace add vercel-labs/agent-browser
/plugin install agent-browser@agent-browser

# 4) 잘 설치됐는지 점검
agent-browser doctor
```

**[claude.ai 채팅 — 웹/앱]**
1. AI가 작업 공간에 CLI를 설치합니다: `npm install -g agent-browser && agent-browser install --with-deps`
   (⚠️ 이 설치는 **해당 대화에서만** 유지됩니다.)
2. 스킬을 영구 등록하려면: AI가 원본의 `skills/agent-browser/` 폴더를 zip으로 만들어 줍니다 → 사용자가 **설정 → 스킬(Capabilities)** 에서 업로드합니다.

**[다른 AI 도구 공통 (Cursor, Codex 등)]**
```bash
npx skills add vercel-labs/agent-browser
```

#### 🔍 최신 버전 확인 방법
```bash
npm view agent-browser version          # npm에 올라온 최신 버전
agent-browser --version                 # 지금 설치된 버전
```
- 변경 내용 확인: https://github.com/vercel-labs/agent-browser/blob/main/CHANGELOG.md

#### 🔄 업데이트 방법
```bash
agent-browser upgrade                   # 본체 + 스킬 내용 함께 최신화
agent-browser doctor                    # 업데이트 후 점검 (오래된 파일 자동 정리)
```
- Claude Code 플러그인은: `/plugin marketplace update agent-browser`
- claude.ai에 업로드한 스킬: 안내문(stub)이라 내용이 거의 바뀌지 않음 → 원본의 `skills/agent-browser/SKILL.md`가 바뀌었을 때만 다시 업로드

#### ✅ 설치 확인 방법
```bash
agent-browser open example.com
agent-browser snapshot -i               # 화면 요소 목록이 나오면 성공
agent-browser close
```

#### 📝 메모
- AI는 처음 사용할 때 반드시 `agent-browser skills get core`를 먼저 읽고 따라야 합니다.
- 로그인이 필요한 사이트에서는 비밀번호를 AI에게 직접 알려주지 말고, 화면에서 직접 입력하세요.

---

### 🔎 find-skills

> **한 줄 설명:** "이런 일 해주는 스킬 있어?"라고 물으면, AI가 공개된 스킬 저장소(skills.sh)에서 쓸 만한 스킬을 찾아 믿을 만한지 확인한 뒤 추천하고 설치까지 도와주는 스킬입니다.

#### 📋 기본 정보

| 항목 | 값 |
|---|---|
| ID | `find-skills` |
| 종류(type) | `skill` |
| 만든 곳 | Vercel (Vercel Labs) |
| 원본(source) | https://github.com/vercel-labs/skills/blob/main/skills/find-skills/SKILL.md |
| 저장소 | `vercel-labs/skills` (폴더: `skills/find-skills`) |
| 스킬 찾아보기 | https://skills.sh |
| 필요 조건 | 스킬 검색·설치 명령(`npx skills`)을 쓰려면 Node.js 필요 |
| 설치된 버전 | **b8bd983** (저장소 커밋 번호 앞 7자리) |
| 마지막 확인일 | 2026-12-09 |
| 업데이트 정책 | `auto-check` |

#### 💡 쉽게 말하면
- **스킬을 찾아주는 스킬**입니다. 이 목록(MY-AI-TOOLKIT)에 넣을 새 도구를 찾을 때 특히 유용합니다.
- 추천하기 전에 설치 수(1천 회 이상 권장), 만든 곳(공식 조직인지), 깃허브 별 개수(100개 미만이면 주의)를 확인하도록 되어 있습니다.
- 내부적으로 `npx skills` 명령(스킬 설치 도구)을 사용합니다.
  - `npx skills find 검색어` : 스킬 검색
  - `npx skills add 주인/저장소@스킬이름` : 스킬 설치
  - `npx skills update` : 설치한 스킬 전부 업데이트

#### ⬇️ 설치 방법

**[Claude Code — 내 컴퓨터]**
```bash
# 컴퓨터 전체(모든 프로젝트)에서 쓰도록 설치. -y는 중간 확인 질문 생략
npx skills add vercel-labs/skills@find-skills -g -y
```

**[claude.ai 채팅 — 웹/앱]**
1. AI가 원본 SKILL.md를 내려받아 **스킬 저장 카드**로 보여줍니다.
2. 사용자가 카드에서 **저장**을 누르면 계정에 등록됩니다.
   (또는 `skills/find-skills/` 폴더를 zip으로 받아 **설정 → 스킬**에서 업로드)

#### 🔍 최신 버전 확인 방법
```bash
git ls-remote https://github.com/vercel-labs/skills HEAD   # 앞 7자리를 [설치된 버전]과 비교
```
- 커밋 번호가 달라도 저장소의 **다른 파일**만 바뀌었을 수 있습니다. 아래로 `skills/find-skills/SKILL.md` 자체가 바뀌었는지 확인합니다.
  - https://github.com/vercel-labs/skills/commits/main/skills/find-skills/SKILL.md

#### 🔄 업데이트 방법
- Claude Code: `npx skills update`
- claude.ai: SKILL.md가 바뀌었으면 AI가 새 내용으로 저장 카드를 다시 보여줌 → 저장

#### ✅ 설치 확인 방법
- Claude에게 "디자인 시스템 관련 스킬 있어?"처럼 물었을 때, 스킬 이름·설치 수·설치 명령을 정리해 추천하면 성공입니다.

#### 📝 메모
- 다른 사람이 만든 스킬은 AI에게 새 지시를 주는 파일입니다. 설치 전에 만든 곳과 내용을 꼭 확인하세요.

---

## 5. 새 항목 추가용 템플릿

> 새 도구를 등록할 때 아래 블록을 복사해서 4장 끝에 붙이고 채웁니다.
> (또는 AI에게 "이걸 md에 새 항목으로 추가해줘"라고 하면 AI가 채워줍니다.)

````markdown
### 🔧 (이름)

> **한 줄 설명:** (무엇을 하는 도구인지 한 문장)

#### 📋 기본 정보

| 항목 | 값 |
|---|---|
| ID | `(영문-소문자-아이디)` |
| 종류(type) | `skill` / `plugin` / `cli` / `mcp` / `file` |
| 만든 곳 | |
| 원본(source) | (깃허브 주소 등 공식 주소) |
| 설치된 버전 | (버전 번호 또는 커밋 앞 7자리, 없으면 날짜) |
| 마지막 확인일 | YYYY-MM-DD |
| 업데이트 정책 | `auto-check` / `pinned`(이 버전 고정, 업데이트 안 함) / `manual` |

#### 💡 쉽게 말하면
-

#### ⬇️ 설치 방법
**[Claude Code]**
```bash
```
**[claude.ai 채팅]**
1.

#### 🔍 최신 버전 확인 방법
```bash
```

#### 🔄 업데이트 방법
```bash
```

#### ✅ 설치 확인 방법
```bash
```

#### 📝 메모
-
````

**버전이 없는 항목(예: 깃허브의 스킬 폴더, 개인 파일)의 버전 적는 법**
- 깃허브 저장소: 커밋 번호 앞 7자리 (확인: `git ls-remote https://github.com/주인/저장소 HEAD`)
- 내 개인 파일: 수정한 날짜 (예: `2026-12-09`)

---

## 6. 변경 기록

| 날짜 | 내용 |
|---|---|
| 2026-12-09 | 파일 생성. `agent-browser` 0.45.0 등록 |
| 2026-12-09 | `find-skills` (b8bd983) 등록 |
