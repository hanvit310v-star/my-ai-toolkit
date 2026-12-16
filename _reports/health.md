## 🩺 VIT TOOLKIT 점검 결과

- 점검 시각: 2026-12-16 16:12 · 환경: Darwin · python 3.9.6
- 요약: 🟢 정상 5 · 🟡 주의 14 · 🔴 문제 1

| 상태 | 스킬 | 점검 항목 | 내용 | 해결 방법 |
|---|---|---|---|---|
| 🔴 | `/vit-design-sfx-make` | 파일 | 없는 파일: scripts/cues.json | 원본에서 빠진 파일 다시 받기 (`툴킷 업데이트해줘`) |
| 🟡 | `/vit-design-sfx-make` | 제한 | 효과음 음원은 직접 준비 · 외부 묶음(vendor/node_modules)은 툴킷에 안 담음 · Claude는 소리를 듣지 못함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-design-figma-make` | 제한 | 랜딩 페이지 규칙(landing-page-design)은 포함하지 않음 · 제작자 개인 규칙이라 간격·글자 크기가 고정값 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-design-hyperframes-make` | 제한 | 원본의 다른 스킬(hyperframes-cli, media-use, hyperframes-registry 등 14개)은 함께 담지 않아 그것을 부르는 일부 기능은 제한됨 · 처음 쓸 때 사용 기록 전송 여부를 사용자에게 먼저 물음 · 원본이 자체 버전 관리를 해서 자동 업데이트 확인 안 함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-design-remotion-make` | 제한 | 원본의 공식 스킬 14개는 담지 않고 설치 방법만 담음 (원본 저장소에 라이선스 파일이 없어 재배포해도 되는지 확인 못 함) · 회사·상업 용도는 Remotion 라이선스 조건을 직접 확인해야 함 · 원본이 자주 바뀌어 자동 업데이트 확인 안 함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-design-video-make` | 제한 | 원본이 약 93MB라 처음 쓸 때 내려받음 · 유료 서비스 키를 쓰면 비용 발생 · 라이선스 AGPL-3.0 · 원본이 자주 바뀌어 자동 업데이트 확인 안 함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-design-website-make` | 제한 | 원본이 약 40MB라 첫 사용 때 내려받음 · 끝날 때 자동 점검(훅)은 안 돌아가서 직접 실행 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-dev-gsd-guide` | 제한 | 설치형 프로그램(훅 등록됨)이라 안내만 담음 · 받은 저장소는 보관됨(새 주소 open-gsd/gsd-core) | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-dev-sound-make` | 제한 | 프로그램이라 안내만 담음 · 이름이 같은 PyPI 패키지는 다른 프로젝트 · 컴퓨터 성능(CPU)만 사용 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-doc-writing-fix` | 제한 | 영어 글 전용 규칙 (한국어 글에는 맞지 않음) | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-kit-skills-find` | 제한 | Claude(웹·앱)에서는 npx 검색이 인터넷 제한으로 막힐 수 있음 — 그때는 skills.sh 웹 검색으로 대신함 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-browser-auto` | 제한 | Claude(웹·앱)에서는 대화마다 프로그램을 새로 설치해야 하고, 작업 공간 인터넷 제한으로 브라우저 내려받기가 막힐 수 있음 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-sns-find` | 제한 | 설치형 프로그램이라 안내만 담음 · 읽기 전용 · 레딧·인스타·X 등은 로그인 필요 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-sound-find` | 제한 | 로그인 없이 1분 100회·하루 1000회 · 사용 조건은 원본 페이지에서 다시 확인 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-video-check` | 제한 | 처음 실행 때 설정 질문이 나옴 · Gemini 방식은 영상이 구글로 올라감 · 로컬 음성 인식은 약 1.5GB 내려받음 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟡 | `/vit-web-video-convert` | 제한 | 프로그램이라 안내만 담음 · 사이트가 바뀌면 자주 업데이트 필요 · 저작권·약관은 사용자 책임 | 제한이 없는 환경(Claude Code 등)에서 쓰기 |
| 🟢 | `/vit-all-skills-guide` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-dev-mcp-make` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-asset-sync` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-assets-auto` | 전체 | 문제 없음 | - |
| 🟢 | `/vit-kit-skills-check` | 전체 | 문제 없음 | - |
