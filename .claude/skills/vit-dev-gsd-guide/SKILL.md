---
name: vit-dev-gsd-guide
description: "💻 긴 개발을 쪼개 시킬 때 (get-shit-done)"
metadata:
  ko-name: "큰 개발을 시키는데 Claude가 중간에 까먹지 않게 단계별로 쪼개고 싶을 때 (설치 안내)"
  category: "dev"
  example: "GSD로 새 프로젝트 시작하고 싶어"
  needs: "Node.js 22 이상 (npx)"
  check: "node --version"
  limits: "설치형 프로그램(훅 등록됨)이라 안내만 담음 · 받은 저장소는 보관됨(새 주소 open-gsd/gsd-core)"
  origin: "get-shit-done"
  source: "https://github.com/open-gsd/gsd-core (받은 주소 gsd-build/get-shit-done 는 보관됨)"
  version: "bdcaab2 (보관본)"
---

<!-- VIT-FAILSAFE:START -->
> 🚨 **작동 실패 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬을 따르다가 필요한 프로그램·파일·연결이 없거나, 명령이 실패하거나, 지금 환경에서 안 되는 기능이 필요하면:
> 1. **성공한 척하거나 말없이 다른 방법으로 넘어가지 말고** 그 자리에서 멈춥니다.
> 2. 아래 형식 그대로 알립니다. 원인은 쉬운 말 한 문장으로 쓰고, 오류 원문을 그대로 붙이지 않습니다.
>
> | 🚨 스킬 작동 알림 | |
> |---|---|
> | 스킬 | `/vit-dev-gsd-guide` |
> | 상태 | 🔴 작동 안 함 / 🟡 일부만 작동 |
> | 원인 | (쉬운 말 한 문장) |
> | 해결 방법 | 1. … 2. … |
> | 지금 할 수 있는 것 | (대신 해 줄 수 있는 일, 없으면 없음) |
>
> 3. 끝에 "전체 상태는 **스킬 점검해줘** 라고 말하면 확인할 수 있어요." 를 붙입니다.
> 4. 툴킷 폴더에 쓸 수 있으면 `_reports/issues.md` 에 `| 날짜 | /vit-dev-gsd-guide | 상태 | 원인 |` 한 줄을 추가합니다.
<!-- VIT-FAILSAFE:END -->

<!-- VIT-UPDATE:START -->
> 🔔 **원본 업데이트 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬로 **작업을 시작하기 전에** 원본이 새로워졌는지 조용히 한 번 확인합니다. (확인 때문에 작업을 막거나 늦추지 않습니다)
> 1. 툴킷 폴더가 보이면 `_reports/update-status.json`에서 `vit-dev-gsd-guide` 항목을 읽습니다. 파일이 3일보다 오래됐거나 항목이 없고 python3도 쓸 수 있으면 `python3 <툴킷>/skills/vit-kit-asset-sync/scripts/check_updates.py <툴킷> vit-dev-gsd-guide` 을 실행합니다. (몇 초, 실패하면 무시)
> 2. 툴킷 폴더가 안 보이거나 확인이 안 되면 **아무 말 없이** 넘어갑니다.
> 3. `update`가 `true`이면 본 작업 **앞에** 아래 한 줄 표를 보여 주고, 이어서 사용자 요청을 평소처럼 처리합니다. 같은 대화에서 두 번 알리지 않습니다. `false`·`null`이면 아무 말도 하지 않습니다.
>
> | 🔔 원본 업데이트 | |
> |---|---|
> | 스킬 | `/vit-dev-gsd-guide` (지금 버전 → 원본 최신 버전) |
> | 바뀐 내용 | (`note` 한 줄) |
> | 업데이트하려면 | **툴킷 업데이트해줘** 라고 말하면 됩니다 (말하기 전에는 바꾸지 않습니다) |
<!-- VIT-UPDATE:END -->

> 🧰 MY-AI-TOOLKIT 메모 — 원래 이름은 `get-shit-done` (GSD · MIT). 받은 주소 https://github.com/gsd-build/get-shit-done 는 **보관됨**, 현재 개발은 https://github.com/open-gsd/gsd-core 입니다.

# 💻 vit-dev-gsd-guide — GSD 개발 흐름 설치·안내

## ⚠️ 먼저 알아둘 것

| 항목 | 내용 |
|---|---|
| 스킬이 아니라 설치형 프로그램 | 보관된 버전 기준으로 명령어 67개(`/gsd:…`)·서브에이전트 33개·훅 15개·CLI로 이뤄져 있어요. 스킬 1개로 바꿀 수 없어서, 이 안내 스킬은 언제·어떻게 설치해 쓰는지만 알려줘요. |
| 받은 주소는 보관됨 | `gsd-build/get-shit-done` README에 "개발은 `open-gsd/gsd-core`로 옮겼다"고 적혀 있어요. 설치는 새 저장소 방법을 따릅니다. |
| 설치하면 Claude 설정이 바뀜 | 설치기가 Claude Code 설정(`settings.json`)에 훅(자동 실행 스크립트)과 상태줄을 등록합니다. 그래서 **설치 전에 반드시 사용자 확인**을 받습니다. |

## 🧭 무엇인가
AI 코딩 도구용 메타 프롬프팅·컨텍스트 엔지니어링·스펙 주도 개발 시스템입니다. 작업을 phase 단위로 **Discuss(논의) → Plan(계획) → Execute(실행) → Verify(검증) → Ship(배포)** 5단계로 돌립니다. (gsd-core 소개 기준)

## 📥 설치 (사용자 확인 후, 내 컴퓨터의 Claude Code에서)
1. 사용자에게 알립니다: "GSD를 설치하면 Claude Code 설정에 훅이 등록돼요. 설치할까요?"
2. 확인되면 실행합니다. (Node.js 22 이상 필요)

```bash
npx @opengsd/gsd-core@latest
```

3. 설치기가 쓸 AI 도구(Claude Code 등)와 설치 범위(전역/현재 프로젝트만)를 묻습니다. 새 저장소 안내대로 `agents/`·`commands/` 파일을 **손으로 복사하지 않습니다.**
4. 설치가 끝나면 Claude Code를 다시 시작합니다. 제거 방법은 설치기의 `--help`로 확인합니다.

## 🗺️ 쓰는 순서 (보관 버전 기준 명령 이름 — 새 버전은 `/gsd:help`로 확인)

| 순서 | 명령 | 단계 |
|---|---|---|
| 1 | `/gsd:new-project` | 새 프로젝트 시작 (깊은 질문 → PROJECT.md) |
| 2 | `/gsd:discuss-phase` | 논의 |
| 3 | `/gsd:plan-phase` | 계획 |
| 4 | `/gsd:execute-phase` | 실행 |
| 5 | `/gsd:verify-work` | 검증 |
| 6 | `/gsd:ship` | 배포 |
| 수시 | `/gsd:progress` · `/gsd:quick` · `/gsd:help` | 진행 확인 · 작은 작업 · 전체 명령 |

## 🛑 안 될 때
- Node.js가 22 미만이거나 없으면 설치하지 말고 `🚨 스킬 작동 알림`으로 알립니다.
- Claude(웹·앱)의 대화 작업 공간은 대화가 끝나면 사라져서 설치해도 소용없습니다. 내 컴퓨터의 Claude Code에서 설치합니다.

## 🔁 업데이트
"툴킷 업데이트해줘" 때: `npm view @opengsd/gsd-core version`으로 최신 버전을 확인하고, 이 문서의 안내가 달라졌으면 고칩니다. 이미 설치한 GSD 자체의 업데이트는 `/gsd:update` 명령이 있습니다. (보관 버전 기준)
