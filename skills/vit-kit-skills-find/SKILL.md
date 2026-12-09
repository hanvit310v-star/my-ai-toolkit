---
name: vit-kit-skills-find
description: "🧰 쓸 만한 스킬 찾고 싶을 때 (find-skills)"
metadata:
  ko-name: "'이런 일 도와주는 스킬 없나?' 싶을 때 (인터넷 검색)"
  category: "kit"
  example: "피그마 관련 스킬 있어?"
  needs: "검색할 때만 Node.js (npx)"
  check: "npx --version"
  limits: "Claude(웹·앱)에서는 npx 검색이 인터넷 제한으로 막힐 수 있음 — 그때는 skills.sh 웹 검색으로 대신함"
  origin: "find-skills"
  source: "https://github.com/vercel-labs/skills/blob/main/skills/find-skills/SKILL.md"
  version: "b8bd983"
---

<!-- VIT-FAILSAFE:START -->
> 🚨 **작동 실패 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬을 따르다가 필요한 프로그램·파일·연결이 없거나, 명령이 실패하거나, 지금 환경에서 안 되는 기능이 필요하면:
> 1. **성공한 척하거나 말없이 다른 방법으로 넘어가지 말고** 그 자리에서 멈춥니다.
> 2. 아래 형식 그대로 알립니다. 원인은 쉬운 말 한 문장으로 쓰고, 오류 원문을 그대로 붙이지 않습니다.
>
> | 🚨 스킬 작동 알림 | |
> |---|---|
> | 스킬 | `/vit-kit-skills-find` |
> | 상태 | 🔴 작동 안 함 / 🟡 일부만 작동 |
> | 원인 | (쉬운 말 한 문장) |
> | 해결 방법 | 1. … 2. … |
> | 지금 할 수 있는 것 | (대신 해 줄 수 있는 일, 없으면 없음) |
>
> 3. 끝에 "전체 상태는 **스킬 점검해줘** 라고 말하면 확인할 수 있어요." 를 붙입니다.
> 4. 툴킷 폴더에 쓸 수 있으면 `_reports/issues.md` 에 `| 날짜 | /vit-kit-skills-find | 상태 | 원인 |` 한 줄을 추가합니다.
<!-- VIT-FAILSAFE:END -->

<!-- VIT-UPDATE:START -->
> 🔔 **원본 업데이트 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬로 **작업을 시작하기 전에** 원본이 새로워졌는지 조용히 한 번 확인합니다. (확인 때문에 작업을 막거나 늦추지 않습니다)
> 1. 툴킷 폴더가 보이면 `_reports/update-status.json`에서 `vit-kit-skills-find` 항목을 읽습니다. 파일이 3일보다 오래됐거나 항목이 없고 python3도 쓸 수 있으면 `python3 <툴킷>/skills/vit-kit-asset-sync/scripts/check_updates.py <툴킷> vit-kit-skills-find` 을 실행합니다. (몇 초, 실패하면 무시)
> 2. 툴킷 폴더가 안 보이거나 확인이 안 되면 **아무 말 없이** 넘어갑니다.
> 3. `update`가 `true`이면 본 작업 **앞에** 아래 한 줄 표를 보여 주고, 이어서 사용자 요청을 평소처럼 처리합니다. 같은 대화에서 두 번 알리지 않습니다. `false`·`null`이면 아무 말도 하지 않습니다.
>
> | 🔔 원본 업데이트 | |
> |---|---|
> | 스킬 | `/vit-kit-skills-find` (지금 버전 → 원본 최신 버전) |
> | 바뀐 내용 | (`note` 한 줄) |
> | 업데이트하려면 | **툴킷 업데이트해줘** 라고 말하면 됩니다 (말하기 전에는 바꾸지 않습니다) |
<!-- VIT-UPDATE:END -->

> 🧰 **MY-AI-TOOLKIT 메모** — 원래 이름은 `find-skills`입니다.
> 사용자가 찾은 스킬을 **설치·추가하겠다고 하면**, 아래의 `npx skills add` 대신 **`vit-kit-asset-sync` 스킬의 절차를 자동으로 이어서**
> MY-AI-TOOLKIT에 `vit-` 이름으로 넣습니다. (그래야 Claude와 Claude Code 양쪽에서 같은 이름으로 쓸 수 있음)
> 추천 결과는 한국어로, 표 형식으로 보여줍니다.

# Find Skills

This skill helps you discover and install skills from the open agent skills ecosystem.

## When to Use This Skill

Use this skill when the user:

- Asks "how do I do X" where X might be a common task with an existing skill
- Says "find a skill for X" or "is there a skill for X"
- Asks "can you do X" where X is a specialized capability
- Expresses interest in extending agent capabilities
- Wants to search for tools, templates, or workflows
- Mentions they wish they had help with a specific domain (design, testing, deployment, etc.)

## What is the Skills CLI?

The Skills CLI (`npx skills`) is the package manager for the open agent skills ecosystem. Skills are modular packages that extend agent capabilities with specialized knowledge, workflows, and tools.

**Key commands:**

- `npx skills find [query] [--owner <owner>]` - Search for skills interactively or by keyword, optionally scoped to a GitHub owner
- `npx skills add <package>` - Install a skill from GitHub or other sources
- `npx skills update` - Update all installed skills

**Browse skills at:** https://skills.sh/

## How to Help Users Find Skills

### Step 1: Understand What They Need

When a user asks for help with something, identify:

1. The domain (e.g., React, testing, design, deployment)
2. The specific task (e.g., writing tests, creating animations, reviewing PRs)
3. Whether this is a common enough task that a skill likely exists

### Step 2: Check the Leaderboard First

Before running a CLI search, check the [skills.sh leaderboard](https://skills.sh/) to see if a well-known skill already exists for the domain. The leaderboard ranks skills by total installs, surfacing the most popular and battle-tested options.

For example, top skills for web development include:
- `vercel-labs/agent-skills` — React, Next.js, web design (100K+ installs each)
- `anthropics/skills` — Frontend design, document processing (100K+ installs)

### Step 3: Search for Skills

If the leaderboard doesn't cover the user's need, run the find command:

```bash
npx skills find [query] [--owner <owner>]
```

For example:

- User asks "how do I make my React app faster?" → `npx skills find react performance`
- User asks "can you help me with PR reviews?" → `npx skills find pr review`
- User asks "I need to create a changelog" → `npx skills find changelog`

### Step 4: Verify Quality Before Recommending

**Do not recommend a skill based solely on search results.** Always verify:

1. **Install count** — Prefer skills with 1K+ installs. Be cautious with anything under 100.
2. **Source reputation** — Official sources (`vercel-labs`, `anthropics`, `microsoft`) are more trustworthy than unknown authors.
3. **GitHub stars** — Check the source repository. A skill from a repo with <100 stars should be treated with skepticism.

### Step 5: Present Options to the User

When you find relevant skills, present them to the user with:

1. The skill name and what it does
2. The install count and source
3. The install command they can run
4. A link to learn more at skills.sh

Example response:

```
I found a skill that might help! The "react-best-practices" skill provides
React and Next.js performance optimization guidelines from Vercel Engineering.
(185K installs)

To install it:
npx skills add vercel-labs/agent-skills@react-best-practices

Learn more: https://skills.sh/vercel-labs/agent-skills/react-best-practices
```

### Step 6: Offer to Install

If the user wants to proceed, you can install the skill for them:

```bash
npx skills add <owner/repo@skill> -g -y
```

The `-g` flag installs globally (user-level) and `-y` skips confirmation prompts.

## Common Skill Categories

When searching, consider these common categories:

| Category        | Example Queries                          |
| --------------- | ---------------------------------------- |
| Web Development | react, nextjs, typescript, css, tailwind |
| Testing         | testing, jest, playwright, e2e           |
| DevOps          | deploy, docker, kubernetes, ci-cd        |
| Documentation   | docs, readme, changelog, api-docs        |
| Code Quality    | review, lint, refactor, best-practices   |
| Design          | ui, ux, design-system, accessibility     |
| Productivity    | workflow, automation, git                |

## Tips for Effective Searches

1. **Use specific keywords**: "react testing" is better than just "testing"
2. **Try alternative terms**: If "deploy" doesn't work, try "deployment" or "ci-cd"
3. **Check popular sources**: Many skills come from `vercel-labs/agent-skills` or `ComposioHQ/awesome-claude-skills`

## When No Skills Are Found

If no relevant skills exist:

1. Acknowledge that no existing skill was found
2. Offer to help with the task directly using your general capabilities
3. Suggest the user could create their own skill with `npx skills init`

Example:

```
I searched for skills related to "xyz" but didn't find any matches.
I can still help you with this task directly! Would you like me to proceed?

If this is something you do often, you could create your own skill:
npx skills init my-xyz-skill
```
