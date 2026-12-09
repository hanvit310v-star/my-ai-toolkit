#!/usr/bin/env bash
# MY-AI-TOOLKIT 새 컴퓨터 한 번에 설치 (Claude Code용 부트스트랩)
#
# 하는 일 (순서대로)
#   1) 툴킷 폴더를 깃허브에서 내려받음 (이미 있으면 최신으로 갱신만)
#   2) skills/ 안의 vit- 스킬을 ~/.claude/skills 에 복사 → Claude Code에서 바로 /vit- 로 보임
#   3) files/install-extras.sh 가 있으면 실행 (스킬이 아닌 에셋의 설치·등록 명령을 넣어 두는 곳)
#
# 사용법
#   bash install.sh             설치 또는 업데이트
#   bash install.sh --dry-run   실제로 바꾸지 않고 무엇을 할지만 보여줌
#
# 안전 장치
#   - ~/.claude/skills 안에서 'vit-'로 시작하는 폴더만 건드립니다. 다른 스킬은 그대로 둡니다.
#   - 툴킷 폴더가 이미 있는데 깃허브 기록이 없는 폴더면, 덮어쓰지 않고 멈춥니다.
#   - 비밀번호·토큰을 묻거나 저장하지 않습니다. (비공개 저장소라 깃허브 로그인은 미리 되어 있어야 함)
set -u
export GIT_TERMINAL_PROMPT=0
REPO_URL="${TOOLKIT_REPO_URL:-https://github.com/hanvit310v-star/my-ai-toolkit.git}"
SKILLS_DIR="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
DRY=0; [ "${1:-}" = "--dry-run" ] && DRY=1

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

say "1/3 툴킷 폴더 준비: $DEST"
if [ -d "$DEST/.git" ]; then
  run git -C "$DEST" pull -q --ff-only origin main || say "   ⚠️ 최신 내용을 받지 못했어요. 지금 있는 내용으로 계속합니다."
elif [ -f "$DEST/MY-AI-TOOLKIT.md" ]; then
  say "   이미 툴킷 폴더가 있어 그대로 씁니다. (깃허브 연결은 업로드할 때 자동으로 됩니다)"
elif [ -e "$DEST" ] && [ -n "$(ls -A "$DEST" 2>/dev/null)" ]; then
  fail "$DEST 폴더에 다른 파일이 들어 있어 덮어쓰지 않고 멈춥니다. TOOLKIT_DIR=다른경로 로 다시 실행하세요."
else
  run git clone -q "$REPO_URL" "$DEST" \
    || fail "깃허브에서 내려받지 못했습니다. 비공개 저장소라 이 컴퓨터에서 깃허브 로그인이 먼저 필요해요. (터미널에서 직접 로그인하세요. 비밀번호·토큰은 Claude에게 붙여 넣지 마세요)"
fi

say "2/3 vit- 스킬을 Claude Code에 등록: $SKILLS_DIR"
[ "$DRY" = 1 ] || mkdir -p "$SKILLS_DIR" || fail "스킬 폴더를 만들지 못했습니다: $SKILLS_DIR"
COUNT=0
for s in "$DEST"/skills/vit-*/; do
  [ -f "${s}SKILL.md" ] || continue
  name="$(basename "$s")"
  run rm -rf "${SKILLS_DIR:?}/$name"
  run cp -R "$s" "$SKILLS_DIR/$name"
  COUNT=$((COUNT+1))
done
say "   스킬 ${COUNT}개 처리"

say "3/3 스킬이 아닌 에셋 설치"
if [ -f "$DEST/files/install-extras.sh" ]; then
  run bash "$DEST/files/install-extras.sh"
else
  say "   설치할 것이 없습니다. (files/install-extras.sh 없음)"
fi

if [ "$DRY" = 1 ]; then
  say "✅ 미리보기 끝 — 아무것도 바뀌지 않았습니다."
else
  say "✅ 설치 완료 — Claude Code를 새로 열고 /vit 를 입력했을 때 목록이 보이면 성공입니다."
  say "   ※ 플러그인(B 방법)과 같이 쓰면 스킬이 두 번 보일 수 있어요. 하나만 쓰세요."
fi
