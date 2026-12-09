## 🩺 VIT TOOLKIT 점검 결과

- 점검 시각: 2026-12-09 13:39 · 환경: Linux · python 3.10.12
- 요약: 🟢 정상 4 · 🟡 주의 9 · 🔴 문제 0

| 상태 | 스킬 | 점검 항목 | 내용 | 해결 방법 |
|---|---|---|---|---|
| 🟡 | `/vit-design-video-make` | 제한 | 원본이 약 93MB라 처음 쓸 때 내려받음 · 유료 서비스 키를 쓰면 비용 발생 · 라이선스 AGPL-3.0 · 원본이 자주 바뀌어 자동 업데이트 확인 안 함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-design-website-make` | 제한 | 원본이 약 40MB라 첫 사용 때 내려받음 · 끝날 때 자동 점검(훅)은 안 돌아가서 직접 실행 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-dev-gsd-guide` | 제한 | 설치형 프로그램(훅 등록됨)이라 안내만 담음 · 받은 저장소는 보관됨(새 주소 open-gsd/gsd-core) | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-dev-sound-make` | 프로그램 | `earshot` 프로그램이 이 환경에 없음 | 필요할 때 AI가 설치를 물어봄 · Python 3.10 이상, ffmpeg·ffprobe (설치하면 약 350MB의 파이썬 패키지가 함께 깔림) |
| 🟡 | `/vit-dev-sound-make` | 제한 | 프로그램이라 안내만 담음 · 이름이 같은 PyPI 패키지는 다른 프로젝트 · 컴퓨터 성능(CPU)만 사용 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-kit-skills-find` | 제한 | Claude(웹·앱)에서는 npx 검색이 인터넷 제한으로 막힐 수 있음 — 그때는 skills.sh 웹 검색으로 대신함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-browser-auto` | 프로그램 | `agent-browser` 프로그램이 이 환경에 없음 | 필요할 때 AI가 설치를 물어봄 · agent-browser 프로그램 |
| 🟡 | `/vit-web-browser-auto` | 제한 | Claude(웹·앱)에서는 대화마다 프로그램을 새로 설치해야 하고, 작업 공간 인터넷 제한으로 브라우저 내려받기가 막힐 수 있음 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-sns-find` | 프로그램 | `agent-reach` 프로그램이 이 환경에 없음 | 필요할 때 AI가 설치를 물어봄 · Python 3.10 이상, uv (없으면 설치 확인 후 설치) |
| 🟡 | `/vit-web-sns-find` | 제한 | 설치형 프로그램이라 안내만 담음 · 읽기 전용 · 레딧·인스타·X 등은 로그인 필요 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-video-check` | 제한 | 처음 실행 때 설정 질문이 나옴 · Gemini 방식은 영상이 구글로 올라감 · 로컬 음성 인식은 약 1.5GB 내려받음 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-video-convert` | 프로그램 | `yt-dlp` 프로그램이 이 환경에 없음 | 필요할 때 AI가 설치를 물어봄 · yt-dlp (영상 합치기·변환에는 ffmpeg도 필요) |
| 🟡 | `/vit-web-video-convert` | 제한 | 프로그램이라 안내만 담음 · 사이트가 바뀌면 자주 업데이트 필요 · 저작권·약관은 사용자 책임 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟢 | `/vit-all-skills-guide` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-dev-mcp-make` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-asset-sync` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-skills-check` | 전체 | 문제 없음 | - |
