---
name: vit-web-browser-auto
description: "🧰[🌐웹] 브라우저를 열고 클릭·입력·캡처·데이터 추출을 자동화. Use for any task that needs a real web browser - open a site, fill forms, take screenshots, scrape data, test web apps."
metadata:
  ko-name: "브라우저 자동 조작"
  category: "web"
  example: "이 사이트 열어서 로그인 버튼 눌러보고 스크린샷 찍어줘"
  needs: "agent-browser 프로그램"
  check: "agent-browser --version"
  limits: "Claude(웹·앱)에서는 대화마다 프로그램을 새로 설치해야 하고, 작업 공간 인터넷 제한으로 브라우저 내려받기가 막힐 수 있음"
  origin: "agent-browser"
  source: "https://github.com/vercel-labs/agent-browser/blob/main/skills/agent-browser/SKILL.md"
  version: "0.45.0"
---

<!-- VIT-FAILSAFE:START -->
> 🚨 **작동 실패 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬을 따르다가 필요한 프로그램·파일·연결이 없거나, 명령이 실패하거나, 지금 환경에서 안 되는 기능이 필요하면:
> 1. **성공한 척하거나 말없이 다른 방법으로 넘어가지 말고** 그 자리에서 멈춥니다.
> 2. 아래 형식 그대로 알립니다. 원인은 쉬운 말 한 문장으로 쓰고, 오류 원문을 그대로 붙이지 않습니다.
>
> | 🚨 스킬 작동 알림 | |
> |---|---|
> | 스킬 | `/vit-web-browser-auto` |
> | 상태 | 🔴 작동 안 함 / 🟡 일부만 작동 |
> | 원인 | (쉬운 말 한 문장) |
> | 해결 방법 | 1. … 2. … |
> | 지금 할 수 있는 것 | (대신 해 줄 수 있는 일, 없으면 없음) |
>
> 3. 끝에 "전체 상태는 **스킬 점검해줘** 라고 말하면 확인할 수 있어요." 를 붙입니다.
> 4. 툴킷 폴더에 쓸 수 있으면 `_reports/issues.md` 에 `| 날짜 | /vit-web-browser-auto | 상태 | 원인 |` 한 줄을 추가합니다.
<!-- VIT-FAILSAFE:END -->

> 🧰 **MY-AI-TOOLKIT 메모** — 이 스킬은 원래 이름이 `agent-browser`인 스킬을 `vit-` 규칙에 맞게 바꾼 것입니다.
> 스킬 이름만 바뀌었고, **실제 프로그램 명령어는 그대로 `agent-browser`** 입니다.
> 프로그램이 없으면 사용자에게 "agent-browser 프로그램 설치가 필요합니다"라고 알리고 확인을 받은 뒤
> `npm i -g agent-browser && agent-browser install` 로 설치합니다. (리눅스 작업 공간이면 `agent-browser install --with-deps`)

# agent-browser

Fast browser automation CLI for AI agents. Chrome/Chromium via CDP with accessibility-tree snapshots and compact `@eN` element refs.

Install: `npm i -g agent-browser && agent-browser install`

## Start here

This file is a discovery stub, not the usage guide. Before running any `agent-browser` command, load the actual workflow content from the CLI:

```bash
agent-browser skills get core             # start here: the loop, waits, common tasks, troubleshooting
```

The core guide ends with a table of references to load for detailed commands and flags. Use `agent-browser skills get core --full` only when you need every reference at once; it is several times larger.

The CLI serves skill content that matches the installed version. This stub cannot change between releases, which is why it only points at `skills get core`.

## Specialized skills

Load a specialized skill when the task falls outside browser web pages:

```bash
agent-browser skills get electron          # Electron desktop apps (VS Code, Slack, Discord, Figma, ...)
agent-browser skills get slack             # Slack workspace automation
agent-browser skills get dogfood           # Exploratory testing / QA / bug hunts
agent-browser skills get derive-client     # Record a HAR, derive a standalone API client for a site
agent-browser skills get webmcp-gen        # Build and validate WebMCP tools for a page
agent-browser skills get modern-web-guidance  # Apply Modern Web Guidance, then verify the page
agent-browser skills get vercel-sandbox    # agent-browser inside Vercel Sandbox microVMs
agent-browser skills get vercel  # Protected Vercel deployments and flag overrides
agent-browser skills get agentcore         # AWS Bedrock AgentCore cloud browsers
```

Run `agent-browser skills list` to see everything available on the installed version.

## Why agent-browser

- Fast native Rust CLI, not a Node.js wrapper
- Works with any AI agent (Cursor, Claude Code, Codex, Continue, Windsurf, etc.)
- Chrome/Chromium via CDP with no Playwright or Puppeteer dependency
- Accessibility-tree snapshots with element refs for reliable interaction
- Sessions, authentication vault, state persistence, video recording
- Specialized skills for Electron apps, Slack, exploratory testing, cloud providers
