## 🩺 VIT TOOLKIT 점검 결과

- 점검 시각: 2026-12-09 13:17 · 환경: Linux · python 3.10.12
- 요약: 🟢 정상 4 · 🟡 주의 4 · 🔴 문제 0

| 상태 | 스킬 | 점검 항목 | 내용 | 해결 방법 |
|---|---|---|---|---|
| 🟡 | `/vit-design-website-make` | 제한 | 원본이 약 40MB라 첫 사용 때 내려받음 · 끝날 때 자동 점검(훅)은 안 돌아가서 직접 실행 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-dev-gsd-guide` | 제한 | 설치형 프로그램(훅 등록됨)이라 안내만 담음 · 받은 저장소는 보관됨(새 주소 open-gsd/gsd-core) | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-kit-skills-find` | 제한 | Claude(웹·앱)에서는 npx 검색이 인터넷 제한으로 막힐 수 있음 — 그때는 skills.sh 웹 검색으로 대신함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-browser-auto` | 프로그램 | `agent-browser` 프로그램이 이 환경에 없음 | 필요할 때 AI가 설치를 물어봄 · agent-browser 프로그램 |
| 🟡 | `/vit-web-browser-auto` | 제한 | Claude(웹·앱)에서는 대화마다 프로그램을 새로 설치해야 하고, 작업 공간 인터넷 제한으로 브라우저 내려받기가 막힐 수 있음 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟢 | `/vit-all-skills-guide` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-dev-mcp-make` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-asset-sync` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-skills-check` | 전체 | 문제 없음 | - |
