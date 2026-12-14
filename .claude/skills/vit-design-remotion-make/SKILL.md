---
name: vit-design-remotion-make
description: "🎨 코드로 모션그래픽 영상을 만들 때 (remotion)"
metadata:
  ko-name: "React 코드로 앱 화면 움직임·모션그래픽을 짜서 MP4 영상으로 뽑고 싶을 때 (설치 안내)"
  category: "design"
  example: "Remotion으로 앱 화면이 튀어나오는 15초 모션그래픽 만들어줘"
  needs: "Node.js (npx 포함)"
  check: "node -v"
  limits: "원본의 공식 스킬 14개는 담지 않고 설치 방법만 담음 (원본 저장소에 라이선스 파일이 없어 재배포해도 되는지 확인 못 함) · 회사·상업 용도는 Remotion 라이선스 조건을 직접 확인해야 함 · 원본이 자주 바뀌어 자동 업데이트 확인 안 함"
  origin: "remotion"
  source: "https://github.com/remotion-dev/skills"
  version: "95b307d"
  update_check: "off"
---

<!-- VIT-FAILSAFE:START -->
> 🚨 **작동 실패 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬을 따르다가 필요한 프로그램·파일·연결이 없거나, 명령이 실패하거나, 지금 환경에서 안 되는 기능이 필요하면:
> 1. **성공한 척하거나 말없이 다른 방법으로 넘어가지 말고** 그 자리에서 멈춥니다.
> 2. 아래 형식 그대로 알립니다. 원인은 쉬운 말 한 문장으로 쓰고, 오류 원문을 그대로 붙이지 않습니다.
>
> | 🚨 스킬 작동 알림 | |
> |---|---|
> | 스킬 | `/vit-design-remotion-make` |
> | 상태 | 🔴 작동 안 함 / 🟡 일부만 작동 |
> | 원인 | (쉬운 말 한 문장) |
> | 해결 방법 | 1. … 2. … |
> | 지금 할 수 있는 것 | (대신 해 줄 수 있는 일, 없으면 없음) |
>
> 3. 끝에 "전체 상태는 **스킬 점검해줘** 라고 말하면 확인할 수 있어요." 를 붙입니다.
> 4. 툴킷 폴더에 쓸 수 있으면 `_reports/issues.md` 에 `| 날짜 | /vit-design-remotion-make | 상태 | 원인 |` 한 줄을 추가합니다.
<!-- VIT-FAILSAFE:END -->

<!-- VIT-UPDATE:START -->
> 🔔 **원본 업데이트 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬로 **작업을 시작하기 전에** 원본이 새로워졌는지 조용히 한 번 확인합니다. (확인 때문에 작업을 막거나 늦추지 않습니다)
> 1. 툴킷 폴더가 보이면 `_reports/update-status.json`에서 `vit-design-remotion-make` 항목을 읽습니다. 파일이 3일보다 오래됐거나 항목이 없고 python3도 쓸 수 있으면 `python3 <툴킷>/skills/vit-kit-asset-sync/scripts/check_updates.py <툴킷> vit-design-remotion-make` 을 실행합니다. (몇 초, 실패하면 무시)
> 2. 툴킷 폴더가 안 보이거나 확인이 안 되면 **아무 말 없이** 넘어갑니다.
> 3. `update`가 `true`이면 본 작업 **앞에** 아래 한 줄 표를 보여 주고, 이어서 사용자 요청을 평소처럼 처리합니다. 같은 대화에서 두 번 알리지 않습니다. `false`·`null`이면 아무 말도 하지 않습니다.
>
> | 🔔 원본 업데이트 | |
> |---|---|
> | 스킬 | `/vit-design-remotion-make` (지금 버전 → 원본 최신 버전) |
> | 바뀐 내용 | (`note` 한 줄) |
> | 업데이트하려면 | **툴킷 업데이트해줘** 라고 말하면 됩니다 (말하기 전에는 바꾸지 않습니다) |
<!-- VIT-UPDATE:END -->

> 🧰 MY-AI-TOOLKIT 메모 — 이 스킬은 **프로그램(Remotion) 설치·사용 안내**입니다. 명령어 이름(`npx remotion …`)은 원본 그대로 씁니다. Remotion 공식 스킬 14개를 이 폴더에 복사하지 않고, **영상 프로젝트 폴더에서 공식 명령으로 받게** 합니다. (항상 최신 · 라이선스 문제 없음)

# 🎨 Remotion으로 코드 모션그래픽 만들기

**Remotion**은 React(웹 화면을 코드로 만드는 도구)로 영상을 짜서 MP4로 뽑는 프로그램입니다. 클로드가 코드를 쓰고, 사용자는 미리보기 화면(Studio)에서 보며 고칩니다.

## 🚦 이 스킬을 쓰는 때
- 앱 화면·글자·도형이 움직이는 **UI 모션그래픽**을 코드로 만들 때
- 같은 틀로 여러 편을 찍어내거나, 글자·색만 바꿔 다시 뽑을 때
- 웹 화면(HTML)으로 짜는 `vit-design-hyperframes-make`와 비교해 고를 때 (둘 다 "코드로 영상 만들기"이며, Remotion은 React 기반)

## 🛠️ 처음 시작하기 (영상 프로젝트용 새 폴더에서 — 툴킷 폴더 안에서 하지 않음)

> ⚠️ 아래 설치 명령은 **프로그램을 내려받아 설치**합니다. 실행 전에 사용자에게 "어느 폴더에 만들지"와 "설치해도 되는지"를 먼저 묻고 확인을 받습니다.

| 순서 | 할 일 | 명령 (공식 문서 기준) |
|---|---|---|
| 1 | 새 영상 프로젝트 만들기 | `npx create-video@latest --yes --blank my-video` |
| 2 | 프로젝트 폴더로 이동 | `cd my-video` |
| 3 | Remotion 공식 스킬 설치 | `npx remotion skills add` |
| 4 | 미리보기 화면(Studio) 켜기 | `npm run dev` → 터미널에 나온 주소를 브라우저로 열기 |
| 5 | 새 터미널에서 클로드 실행 | `cd my-video` → `claude` |

- 3번이 끝나면 클로드에서 `/remotion-best-practices`, `/remotion-create`, `/remotion-render` 같은 공식 스킬을 쓸 수 있습니다.
- Remotion이 아직 설치되지 않은 폴더라면 3번 대신 `npx skills add remotion-dev/skills` 를 씁니다.
- 첫 시험 요청 예: `/remotion-best-practices 커피숍 "Morning Press"의 10초 타이틀 애니메이션을 만들어줘. 배경은 크림색, 글자는 진초록. 제목이 위로 슬라이드해 들어와서 멈춰 있게.`

## 🧩 공식 스킬 14개 (설치하면 생김)

| 스킬 | 언제 |
|---|---|
| `/remotion-best-practices` | 뭘 써야 할지 모를 때 (나머지를 모두 안내하는 입구) |
| `/remotion-create` | 새 프로젝트·새 영상(Composition) 만들 때 |
| `/remotion-markup` | 화면 구성·애니메이션·글꼴·소리·타이밍 코드를 쓸 때 |
| `/remotion-studio` | 미리보기 화면을 켤 때 |
| `/remotion-render` | MP4·이미지로 뽑거나 편집 가능한 타임라인으로 내보낼 때 |
| `/remotion-interactivity` | Studio에서 요소를 클릭해 직접 고칠 수 있게 코드를 짤 때 |
| `/remotion-captions` | 자막을 만들거나 보여줄 때 |
| `/remotion-elements` | 제목·배경·차트 같은 완성 부품을 가져다 쓸 때 |
| `/remotion-maps` | 지도·경로 애니메이션을 만들 때 |
| `/remotion-docs` | 공식 문서를 검색할 때 |
| `/remotion-upgrade` | Remotion과 스킬을 최신으로 올릴 때 |
| `/remotion-license` | 라이선스 조건을 물을 때 |
| `/remotion-multimedia` · `/remotion-saas` | 영상·소리 정보 읽기 · 영상 만드는 서비스를 만들 때 |

## 🎬 퀄리티를 올리는 순서 (인스타 모션그래픽 레퍼런스 조사 기준)

1. **스케치와 시간표를 먼저** — 장면별 스케치 + "0~2초: 알림이 위에서 내려옴"처럼 구간별 움직임을 적은 `prompt.md`를 클로드에게 줍니다.
2. **스타일을 하나로 고정** — 색·글꼴·둥글기·그림자를 먼저 정합니다.
3. **움직임 지시를 구체적으로** — "스프링(살짝 넘쳤다 자리 잡는 움직임)", 요소마다 시차, 속도는 100~500ms 안팎에서 시작해 고칩니다.
4. **소리는 따로** — 효과음은 `vit-web-sound-find`(무료 음원 찾기)·`vit-design-sfx-make`(영상에 효과음 입히기)로 움직임 순간에 맞춥니다. 소리 스타일은 하나로 통일합니다.
5. **영상을 보고 구체적으로 고치기** — "2.3초 지점 튕김이 너무 크다"처럼 초 단위로 말합니다.

## 🛡️ 이 스킬을 넣을 때 한 보안 검사 기록
- 원본: `remotion-dev/skills` · 커밋 `95b307d` (2026-12-07) · 확인일 2026-12-14
- 결과: 🔴 0건 · 🟡 179건 · **C등급 검토 후 통과** · 지문 `18f73ee4ded9`
- 🟡의 대부분은 문서 속 설치 안내(128건)와 저장소 관리용 스크립트의 폴더 위치 변수 읽기(13건)였고, 실행되는 코드는 `prep-cesium-path.mjs` 1개(파일 읽기·쓰기만 함)였습니다.
- 이 스킬 폴더에는 위 원본 파일을 **복사하지 않았습니다.** 공식 명령으로 받을 때는 그 시점의 새 버전이 들어오므로, 받은 뒤 `/remotion-upgrade` 또는 `vit-kit-asset-sync`의 검사 절차로 다시 확인합니다.

## ⚖️ 라이선스·비용 (확인 필요)
- Remotion은 **회사·상업 용도에 라이선스 조건이 있을 수 있습니다.** 이 스킬은 구체적인 조건을 확인하지 못했습니다. 포트폴리오·수업용인지, 회사 일인지에 따라 달라지므로 쓰기 전에 https://www.remotion.dev/docs/license 에서 확인하세요.
