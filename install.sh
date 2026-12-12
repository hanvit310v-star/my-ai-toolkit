#!/usr/bin/env bash
# MY-AI-TOOLKIT 새 컴퓨터 한 번에 설치 (Claude Code용 부트스트랩)
#
# 하는 일 (순서대로)
#   1) 툴킷 폴더를 깃허브에서 내려받음 (이미 있으면 최신으로 갱신만)
#   2) skills/ 안의 vit- 스킬을 ~/.claude/skills 에 복사 → Claude Code에서 바로 /vit- 로 보임
#   3) files/install-extras.sh 가 있으면 실행 (스킬이 아닌 에셋의 설치·등록 명령을 넣어 두는 곳)
#   4) files/claude-routing.md(요청 → 스킬 안내표)를 ~/.claude/CLAUDE.md 에 등록
#      → 어느 폴더에서 작업해도 프롬프트에 맞는 스킬이 자동으로 쓰이게 함
#
# CLAUDE.md 안전 장치: 표시(<!-- MY-AI-TOOLKIT:START/END -->) 사이만 쓰고 고칩니다.
#   표시 밖의 내용(다른 개인 설정)은 건드리지 않고, 바꾸기 전에 .bak 백업을 만듭니다.
#
# 사용법
#   bash install.sh             설치 또는 업데이트
#   bash install.sh --dry-run   실제로 바꾸지 않고 무엇을 할지만 보여줌
#   bash install.sh --with-skills  플러그인으로 이미 등록돼 있어도 스킬 폴더 복사를 강제로 함 (보통 불필요)
#   bash install.sh --tools     위 설치 뒤에, 스킬이 쓰는 프로그램(ffmpeg·yt-dlp 등) 중 없는 것만
#                               목록으로 보여주고 하나씩 y/n 확인을 받은 뒤 설치 (확인 없이는 설치 안 함)
#
# 안전 장치
#   - 플러그인(my-ai-toolkit)으로 이미 등록돼 있으면 스킬 복사는 건너뜁니다. (같은 스킬이 두 번 보이면 목록 토큰이 두 배가 됨)
#   - ~/.claude/skills 안에서 'vit-'로 시작하는 폴더만 건드립니다. 다른 스킬은 그대로 둡니다.
#   - 툴킷 폴더가 이미 있는데 깃허브 기록이 없는 폴더면, 덮어쓰지 않고 멈춥니다.
#   - 비밀번호·토큰을 묻거나 저장하지 않습니다. (공개 저장소라 깃허브 로그인 없이 내려받을 수 있습니다)
set -u
export GIT_TERMINAL_PROMPT=0
REPO_URL="${TOOLKIT_REPO_URL:-https://github.com/hanvit310v-star/my-ai-toolkit.git}"
SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
CLAUDE_MD="${CLAUDE_MD_PATH:-$HOME/.claude/CLAUDE.md}"
DRY=0; TOOLS=0; WITH_SKILLS=0
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    --tools)   TOOLS=1 ;;
    --with-skills) WITH_SKILLS=1 ;;
    *) echo "❌ 알 수 없는 옵션: $a  (쓸 수 있는 것: --dry-run, --tools, --with-skills)"; exit 1 ;;
  esac
done

say()  { echo "$*"; }
fail() { echo "❌ 설치 실패: $1"; exit 1; }
run()  { if [ "$DRY" = 1 ]; then echo "   (미리보기) $*"; else "$@"; fi; }

command -v git >/dev/null 2>&1 || fail "git 프로그램이 없습니다. 맥은 터미널에 'xcode-select --install' 을 입력해 설치하세요."

# 이 파일이 이미 툴킷 폴더 안에 있으면 그 폴더를 그대로 씁니다.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -f "$HERE/MY-AI-TOOLKIT.md" ]; then
  DEST="$HERE"
else
  DEST="${TOOLKIT_DIR:-$HOME/MY-AI-TOOLKIT}"
fi

say "1/4 툴킷 폴더 준비: $DEST"
if [ -d "$DEST/.git" ]; then
  run git -C "$DEST" pull -q --ff-only origin main || say "   ⚠️ 최신 내용을 받지 못했어요. 지금 있는 내용으로 계속합니다."
elif [ -f "$DEST/MY-AI-TOOLKIT.md" ]; then
  say "   이미 툴킷 폴더가 있어 그대로 씁니다. (깃허브 연결은 업로드할 때 자동으로 됩니다)"
elif [ -e "$DEST" ] && [ -n "$(ls -A "$DEST" 2>/dev/null)" ]; then
  fail "$DEST 폴더에 다른 파일이 들어 있어 덮어쓰지 않고 멈춥니다. TOOLKIT_DIR=다른경로 로 다시 실행하세요."
else
  run git clone -q "$REPO_URL" "$DEST" \
    || fail "깃허브에서 내려받지 못했습니다. 인터넷 연결과 저장소 주소를 확인하세요. (비밀번호·토큰은 Claude에게 붙여 넣지 마세요)"
fi

say "2/4 vit- 스킬을 Claude Code에 등록: $SKILLS_DIR"
PLUGINS_JSON="${CLAUDE_PLUGINS_JSON:-$HOME/.claude/plugins/installed_plugins.json}"
SKIP_COPY=0
if [ "$WITH_SKILLS" = 0 ] && [ -f "$PLUGINS_JSON" ] && grep -q "my-ai-toolkit" "$PLUGINS_JSON" 2>/dev/null; then
  SKIP_COPY=1
  say "   이미 플러그인(my-ai-toolkit)으로 등록돼 있어 스킬 복사는 건너뜁니다. (중복 방지 · 강제하려면 --with-skills)"
fi
[ "$DRY" = 1 ] || [ "$SKIP_COPY" = 1 ] || mkdir -p "$SKILLS_DIR" || fail "스킬 폴더를 만들지 못했습니다: $SKILLS_DIR"
COUNT=0
for s in "$DEST"/skills/vit-*/; do
  [ "$SKIP_COPY" = 1 ] && break
  [ -f "${s}SKILL.md" ] || continue
  name="$(basename "$s")"
  run rm -rf "${SKILLS_DIR:?}/$name"
  run cp -R "$s" "$SKILLS_DIR/$name"
  COUNT=$((COUNT+1))
done
say "   스킬 ${COUNT}개 처리"

say "3/4 스킬이 아닌 에셋 설치"
if [ -f "$DEST/files/install-extras.sh" ]; then
  run bash "$DEST/files/install-extras.sh"
else
  say "   설치할 것이 없습니다. (files/install-extras.sh 없음)"
fi

say "4/4 요청 → 스킬 안내표를 Claude 전체 설정에 등록: $CLAUDE_MD"
ROUTING="$DEST/files/claude-routing.md"
M_START="<!-- MY-AI-TOOLKIT:START (자동 관리 구간 — 이 두 줄 사이는 install.sh가 갱신합니다) -->"
M_END="<!-- MY-AI-TOOLKIT:END -->"
if [ ! -f "$ROUTING" ]; then
  say "   안내표 파일(files/claude-routing.md)이 없어 건너뜁니다."
elif [ "$DRY" = 1 ]; then
  say "   (미리보기) 기존 CLAUDE.md 백업 후, 표시 사이에 안내표를 넣거나 갱신합니다."
else
  mkdir -p "$(dirname "$CLAUDE_MD")" || fail "설정 폴더를 만들지 못했습니다: $(dirname "$CLAUDE_MD")"
  TMP="$(mktemp)"
  if [ -f "$CLAUDE_MD" ]; then
    cp "$CLAUDE_MD" "$CLAUDE_MD.bak" || fail "백업을 만들지 못해 멈춥니다."
    if grep -qF "<!-- MY-AI-TOOLKIT:START" "$CLAUDE_MD" && grep -qF "$M_END" "$CLAUDE_MD"; then
      # 표시 구간만 새 내용으로 교체
      awk -v s="MY-AI-TOOLKIT:START" -v e="$M_END" -v f="$ROUTING" -v ms="$M_START" '
        index($0, s) { print ms; while ((getline line < f) > 0) print line; skip=1; next }
        skip && index($0, e) { print e; skip=0; next }
        !skip { print }
      ' "$CLAUDE_MD" > "$TMP"
      say "   기존 안내표를 최신으로 갱신했습니다. (백업: CLAUDE.md.bak)"
    else
      # 표시가 없으면 맨 끝에 추가
      { cat "$CLAUDE_MD"; echo; echo "$M_START"; cat "$ROUTING"; echo "$M_END"; } > "$TMP"
      say "   기존 CLAUDE.md 끝에 안내표를 추가했습니다. (백업: CLAUDE.md.bak)"
    fi
  else
    { echo "$M_START"; cat "$ROUTING"; echo "$M_END"; } > "$TMP"
    say "   CLAUDE.md를 새로 만들어 안내표를 넣었습니다."
  fi
  mv "$TMP" "$CLAUDE_MD" || fail "CLAUDE.md를 저장하지 못했습니다."
fi

if [ "$DRY" = 1 ]; then
  say "✅ 미리보기 끝 — 아무것도 바뀌지 않았습니다."
else
  say "✅ 설치 완료 — Claude Code를 새로 열고 /vit 를 입력했을 때 목록이 보이면 성공입니다."
  say "   ※ 플러그인(B 방법)과 같이 쓰면 스킬이 두 번 보일 수 있어요. 하나만 쓰세요."
fi

# ---------------------------------------------------------------
# --tools : 스킬이 쓰는 프로그램 설치 (없는 것만, 하나씩 확인받고)
# 설치 명령은 각 스킬(SKILL.md)에 적힌 것을 그대로 씁니다.
# ---------------------------------------------------------------
if [ "$TOOLS" = 1 ]; then
  say ""
  say "🔧 필요한 프로그램 확인 (이미 있는 건 건너뜁니다)"
  HAS_BREW=0; command -v brew >/dev/null 2>&1 && HAS_BREW=1
  # 이름|확인 명령|설명|설치 명령|필요한 도구
  TOOL_LIST=(
    "ffmpeg|ffmpeg|영상·소리 변환 (영상 만들기·분석·내려받기 스킬이 씀)|brew install ffmpeg|brew"
    "yt-dlp|yt-dlp|영상·mp3·자막 내려받기|brew install yt-dlp|brew"
    "agent-browser|agent-browser|사이트 대신 조작 (브라우저도 함께 내려받음)|npm i -g agent-browser && agent-browser install|npm"
    "agent-reach|agent-reach|유튜브·SNS 글 읽기 (uv가 먼저 필요)|uv tool install https://github.com/Panniantong/Agent-Reach/releases/download/v1.6.1/agent-reach.zip|uv"
    "earshot|earshot|효과음 만들기 (약 350MB 파이썬 패키지가 함께 깔림)|python3 -m pip install \"earshot @ git+https://github.com/Leonxlnx/earshot@v1.0.0\"|python3"
  )
  MISSING=()
  for t in "${TOOL_LIST[@]}"; do
    IFS='|' read -r tname tcmd tdesc tinst tneed <<<"$t"
    if command -v "$tcmd" >/dev/null 2>&1; then say "   🟢 $tname 이미 있음"; else MISSING+=("$t"); say "   🟡 $tname 없음 — $tdesc"; fi
  done
  if [ "${#MISSING[@]}" = 0 ]; then
    say "   ✅ 모두 준비되어 있습니다."
  elif [ "$DRY" = 1 ]; then
    say "   (미리보기) 위 🟡 프로그램을 하나씩 확인받고 설치합니다."
  elif [ ! -t 0 ]; then
    say "   ⚠️ 터미널에서 직접 실행해야 확인(y/n)을 받을 수 있어요. 설치는 하지 않았습니다."
  else
    for t in "${MISSING[@]}"; do
      IFS='|' read -r tname tcmd tdesc tinst tneed <<<"$t"
      if ! command -v "$tneed" >/dev/null 2>&1; then
        case "$tneed" in
          brew) say "   ⏭️ $tname 건너뜀: Homebrew가 필요해요. https://brew.sh 안내대로 먼저 설치하세요." ;;
          uv)   say "   ⏭️ $tname 건너뜀: uv가 필요해요. Claude Code에서 \"agent-reach 설치해줘\"라고 하면 스킬이 안내합니다." ;;
          *)    say "   ⏭️ $tname 건너뜀: $tneed 가 먼저 필요해요." ;;
        esac
        continue
      fi
      say ""
      say "   📦 $tname — $tdesc"
      say "      실행할 명령: $tinst"
      read -r -p "      설치할까요? (y/n) " ans
      if [ "$ans" = "y" ] || [ "$ans" = "Y" ]; then
        bash -c "$tinst" && say "      ✅ $tname 설치 끝" || say "      ❌ $tname 설치에 실패했어요. 위 오류를 확인하세요."
      else
        say "      ⏭️ 건너뜀"
      fi
    done
  fi
fi
