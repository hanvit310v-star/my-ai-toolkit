# 🧰 VIT TOOLKIT 목록 (자동 생성 — 직접 고치지 말 것)

- 마지막 생성: 2026-12-09
- 스킬 수: 4개

## 🌐 웹·브라우저 (1)

### /vit-web-browser-auto
- ko-name: 브라우저 자동 조작
- summary: 🧰[🌐웹] 브라우저를 열고 클릭·입력·캡처·데이터 추출을 자동화. Use for any task that needs a real web browser - open a site, fill forms, take screenshots, scrape data, test web apps.
- example: 이 사이트 열어서 로그인 버튼 눌러보고 스크린샷 찍어줘
- needs: agent-browser 프로그램 (처음 쓸 때 AI가 설치를 물어봄)
- origin: agent-browser
- version: 0.45.0

## 🧰 툴킷 관리 (3)

### /vit-kit-asset-sync
- ko-name: 툴킷 자동 관리
- summary: 🧰[🧰툴킷] 받은 스킬·플러그인·파일을 vit- 스킬로 바꿔 툴킷에 넣고 최신화. Use when the user shares a skill, plugin, repo or file, or says 넣어줘, 추가해, 정리해, 업데이트, 최신화, 툴킷.
- example: 이거 툴킷에 넣어줘
- needs: MY-AI-TOOLKIT 폴더 (없으면 깃허브에서 받아옴), python3
- origin: 직접 만듦
- version: 1.0

### /vit-kit-skills-find
- ko-name: 스킬 찾아 추천
- summary: 🧰[🧰툴킷] 필요한 기능의 스킬을 찾아 품질을 확인하고 추천. Use when the user asks "is there a skill for X", "find a skill", "how do I do X", or wants to extend capabilities.
- example: 피그마 관련 스킬 있어?
- needs: 검색할 때만 Node.js (npx)
- origin: find-skills
- version: b8bd983

### /vit-kit-skills-guide
- ko-name: 내 스킬 안내
- summary: 🧰[🧰툴킷] 내가 모은 vit- 스킬 전체를 분류별로 안내. Use when the user asks what skills or tools they have, which skill to use, or says 뭐 쓸 수 있어, 내 스킬, 도구 목록, 어떤 스킬.
- example: 내 스킬 뭐 있어?
- needs: 없음
- origin: 직접 만듦
- version: 1.0
