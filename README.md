# 🧰 MY AI TOOLKIT

> **이 저장소의 모든 에셋은 `vit-`로 시작하는 스킬입니다.**
> 내가 모은 스킬·플러그인·파일을 `vit-` 스킬로 통일해서, **Claude와 Claude Code 어디서든 같은 이름으로** 씁니다.
> 새로 넣는 에셋도 AI가 자동으로 `vit-` 이름을 붙여 줍니다.

---

## ⭐ 이름 규칙: `vit-분류-대상-동작`

```
vit-web-browser-auto     →  vit(내 표시) · web(분류) · browser(대상) · auto(동작)
```

| 분류 | 📋 `all` | 🎨 `design` | 🌐 `web` | 📄 `doc` | 📊 `data` | 💻 `dev` | ⚡ `work` | 🧰 `kit` |
|---|---|---|---|---|---|---|---|---|
| 뜻 | 전체 안내 | 디자인 | 웹·브라우저 | 문서·글쓰기 | 데이터 | 개발 | 업무 자동화 | 툴킷 관리 |

Claude Code에서 `/vit`를 치면 **내 스킬만** 모아서 보여요. (`/vit-web` → 웹 스킬만)
스킬 옆 설명은 **한국어 20자 안팎**으로 짧게, 받아 온 에셋은 끝에 원래 이름을 붙여요. (예: `🌐 웹사이트 열고 클릭·입력·캡처 (agent-browser)`)
`/vit`를 치면 **📋 `vit-all-skills-guide`(전체 안내)가 맨 위**에 와요.

---

## 💬 쓰는 법 — 짧게 말하면 끝

| 하고 싶은 일 | 이렇게 말하세요 |
|---|---|
| 뭐가 있는지 보기 | `/vit-all-skills-guide` 또는 `내 스킬 뭐 있어?` |
| 새로 받은 것 넣기 | 파일·주소를 **그냥 주기만** 하면 끝 |
| 받아 둔 것 한꺼번에 | `_inbox`에 넣고 `정리해줘` |
| 최신 버전으로 | `툴킷 업데이트해줘` |
| 안 될 때 | `스킬 점검해줘` → 🟢🟡🔴 표로 원인과 해결법 |

이름 짓기, zip 만들기, 목록 정리, **깃허브 업로드**까지 **AI가 알아서** 합니다.
스킬이 작동하지 않으면 AI가 **🚨 스킬 작동 알림**으로 원인과 해결법을 바로 알려 줍니다.

---

## 📥 처음 한 번 등록 (하나만)

| 방법 | 적용되는 곳 |
|---|---|
| 🟢 **A.** `claude-ai/`의 zip을 Claude *사용자 지정 → 스킬*에 업로드 (또는 AI가 띄우는 저장 카드) | Claude + Claude Code |
| 🔵 **B.** Claude Code에서 `/plugin marketplace add hanvit310v-star/my-ai-toolkit` → `/plugin install my-ai-toolkit@my-ai-toolkit` | Claude Code만 |

---

## 📋 들어 있는 스킬 <!-- COUNT:START -->5개 (마지막 빌드 2026-12-09)<!-- COUNT:END -->

<!-- CATALOG:START -->
| 분류 | 스킬 이름 (부르는 법) | 하는 일 | 이렇게 말해 보세요 | 원래 이름 | 버전 |
|---|---|---|---|---|---|
| 📋 전체 안내 | `/vit-all-skills-guide` | 내 스킬 전체 안내 | 내 스킬 뭐 있어? | 직접 만듦 | 2.1 |
| 🌐 웹·브라우저 | `/vit-web-browser-auto` | 브라우저 자동 조작 | 이 사이트 열어서 로그인 버튼 눌러보고 스크린샷 찍어줘 | agent-browser | 0.45.0 |
| 🧰 툴킷 관리 | `/vit-kit-asset-sync` 🤖자동 | 툴킷 자동 관리 (부를 필요 없음) | (스킬·파일을 그냥 주기만 하면 자동) | 직접 만듦 | 1.1 |
| 🧰 툴킷 관리 | `/vit-kit-skills-check` | 스킬 작동 점검 | 스킬 점검해줘 | 직접 만듦 | 1.0 |
| 🧰 툴킷 관리 | `/vit-kit-skills-find` | 새 스킬 찾아 추천 (인터넷 검색) | 피그마 관련 스킬 있어? | find-skills | b8bd983 |
<!-- CATALOG:END -->

---

📖 자세한 규칙과 AI 지시는 [`MY-AI-TOOLKIT.md`](MY-AI-TOOLKIT.md)에 있습니다.
