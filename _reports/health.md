## 🩺 VIT TOOLKIT 점검 결과

- 점검 시각: 2026-12-09 20:49 · 환경: Linux · python 3.13.18
- 요약: 🟢 정상 3 · 🟡 주의 2 · 🔴 문제 0

| 상태 | 스킬 | 점검 항목 | 내용 | 해결 방법 |
|---|---|---|---|---|
| 🟡 | `/vit-kit-skills-find` | 제한 | Claude(웹·앱)에서는 npx 검색이 인터넷 제한으로 막힐 수 있음 — 그때는 skills.sh 웹 검색으로 대신함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-browser-auto` | 프로그램 | `agent-browser` 프로그램이 이 환경에 없음 | 처음 쓸 때 AI가 설치를 물어봄 · 필요: agent-browser 프로그램 (처음 쓸 때 AI가 설치를 물어봄) |
| 🟡 | `/vit-web-browser-auto` | 제한 | Claude(웹·앱)에서는 대화마다 프로그램을 새로 설치해야 하고, 작업 공간 인터넷 제한으로 브라우저 내려받기가 막힐 수 있음 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟢 | `/vit-kit-asset-sync` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-skills-check` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-skills-guide` | 전체 | 문제 없음 | - |
