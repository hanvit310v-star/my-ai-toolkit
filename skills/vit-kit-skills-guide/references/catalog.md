# 🧰 VIT TOOLKIT 목록 (자동 생성 — 직접 고치지 말 것)

- 마지막 생성: 2026-12-09
- 스킬 수: 5개

## 🌐 웹·브라우저 (1)

### /vit-web-browser-auto
- ko-name: 브라우저 자동 조작
- summary: 🌐 웹사이트 열고 클릭·입력·캡처
- example: 이 사이트 열어서 로그인 버튼 눌러보고 스크린샷 찍어줘
- needs: agent-browser 프로그램
- check: agent-browser --version
- limits: Claude(웹·앱)에서는 대화마다 프로그램을 새로 설치해야 하고, 작업 공간 인터넷 제한으로 브라우저 내려받기가 막힐 수 있음
- origin: agent-browser
- version: 0.45.0

## 🧰 툴킷 관리 (4)

### /vit-kit-asset-sync
- ko-name: 툴킷 자동 관리
- summary: 🧰 받은 에셋 툴킷에 추가·최신화
- example: 이거 툴킷에 넣어줘
- needs: MY-AI-TOOLKIT 폴더 (없으면 깃허브에서 받아옴), python3
- check: 없음
- limits: 없음
- origin: 직접 만듦
- version: 1.0

### /vit-kit-skills-check
- ko-name: 스킬 작동 점검
- summary: 🧰 안 되는 스킬 점검·해결법
- example: 스킬 점검해줘
- needs: python3 (점검 스크립트), 툴킷 폴더가 있으면 더 자세히 점검
- check: 없음
- limits: 없음
- origin: 직접 만듦
- version: 1.0

### /vit-kit-skills-find
- ko-name: 스킬 찾아 추천
- summary: 🧰 필요한 스킬 찾아서 추천
- example: 피그마 관련 스킬 있어?
- needs: 검색할 때만 Node.js (npx)
- check: npx --version
- limits: Claude(웹·앱)에서는 npx 검색이 인터넷 제한으로 막힐 수 있음 — 그때는 skills.sh 웹 검색으로 대신함
- origin: find-skills
- version: b8bd983

### /vit-kit-skills-guide
- ko-name: 내 스킬 안내
- summary: 🧰 내 스킬 목록 한눈에 안내
- example: 내 스킬 뭐 있어?
- needs: 없음
- check: 없음
- limits: 없음
- origin: 직접 만듦
- version: 1.0
