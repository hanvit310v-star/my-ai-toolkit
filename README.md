# 🧰 MY AI TOOLKIT

내가 쓰는 AI 스킬·플러그인·파일을 **폴더 하나에 모아 두고, Claude에게 주면 바로 적용되게** 만든 도구 모음입니다.

---

## 🚀 쓰는 방법

### 🟢 Claude Code — 한 번 설치하면 계속 적용 (추천)
Claude Code 대화창에 입력:
```
/plugin marketplace add hanvit310v-star/my-ai-toolkit
/plugin install my-ai-toolkit@my-ai-toolkit
```
> 비공개 저장소라 컴퓨터에 깃허브 로그인(`gh auth login`)이 되어 있어야 합니다.

### 🟡 어떤 Claude든 — 이번 대화에서 바로 쓰기
1. 이 폴더를 연결하거나 zip으로 첨부
2. `MY-AI-TOOLKIT 불러와줘` 라고 보내기

### 🔄 최신 버전으로 업데이트
폴더를 주고 `MY-AI-TOOLKIT의 항목을 모두 최신 버전으로 업데이트해줘` → 바뀐 폴더를 깃허브에 다시 올리기

---

## 📂 폴더 구조

| 위치 | 내용 |
|---|---|
| `MY-AI-TOOLKIT.md` | 목차 + AI 실행 지시서 (버전, 설명, 업데이트 방법) |
| `skills/` | 스킬 실제 파일 |
| `files/` | 내 참고 파일 (디자인 가이드, 프롬프트 등) |
| `.claude-plugin/` | Claude Code가 이 저장소를 플러그인으로 인식하게 하는 설정 |

---

## 📋 들어 있는 도구

| 이름 | 설명 |
|---|---|
| agent-browser | AI가 웹 브라우저를 직접 열고 클릭·입력·캡처하게 해주는 도구 (처음 쓸 때 프로그램 설치 필요) |
| find-skills | "이런 거 하는 스킬 있어?"라고 물으면 쓸 만한 스킬을 찾아 추천·설치해주는 스킬 |
