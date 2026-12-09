#!/usr/bin/env bash
# MY-AI-TOOLKIT → 깃허브 자동 업로드 (vit-kit-asset-sync 전용)
#
# 사용법:  bash push.sh <툴킷 폴더> "커밋 메시지"
#
# - 툴킷 폴더가 아직 git 저장소가 아니면, 처음 한 번 깃허브 저장소와 자동으로 연결합니다.
#   (폴더 안의 파일은 그대로 두고, 깃허브의 기록만 맞춰 옵니다)
# - 바뀐 파일만 올리고, 바뀐 게 없으면 아무것도 하지 않습니다.
# - 실패하면 이유를 한국어 한 줄로 알려주고 종료 코드 1을 돌려줍니다.
set -u
export GIT_TERMINAL_PROMPT=0   # 로그인 물음에서 멈추지 않고 바로 실패 처리
REPO_URL="${TOOLKIT_REPO_URL:-https://github.com/hanvit310v-star/my-ai-toolkit.git}"
DIR="${1:?툴킷 폴더 경로가 필요합니다}"
MSG="${2:-툴킷 자동 업데이트}"

fail() { echo "❌ 깃허브 업로드 실패: $1"; exit 1; }

command -v git >/dev/null 2>&1 || fail "이 환경에 git 프로그램이 없습니다."
cd "$DIR" || fail "툴킷 폴더를 열 수 없습니다: $DIR"
[ -f MY-AI-TOOLKIT.md ] || fail "MY-AI-TOOLKIT 폴더가 아닙니다: $DIR"

# 처음 연결하기 전에 깃허브에 닿을 수 있는지 먼저 확인 (실패해도 폴더에 .git 찌꺼기를 남기지 않음)
if [ ! -d .git ]; then
  git ls-remote --exit-code "$REPO_URL" HEAD >/dev/null 2>&1 \
    || fail "깃허브 저장소에 접속하지 못했습니다. (비공개 저장소라 깃허브 로그인이 필요해요: gh auth login · 또는 이 환경에서 인터넷이 막혀 있을 수 있어요)"
fi

if [ ! -d .git ]; then
  echo "🔗 처음 한 번: 깃허브 저장소와 연결합니다"
  git init -q || fail "git 저장소를 만들지 못했습니다."
  git remote add origin "$REPO_URL"
  git fetch -q origin main || { rm -rf .git; fail "깃허브에서 기록을 받지 못했습니다. (비공개 저장소라 깃허브 로그인이 필요해요: gh auth login)"; }
  git reset -q --mixed origin/main || { rm -rf .git; fail "깃허브 기록과 맞추지 못했습니다."; }
  git branch -q -M main
  git branch -q -u origin/main main 2>/dev/null || true
fi

git pull -q --rebase --autostash origin main 2>/dev/null || echo "⚠️  최신 내용을 먼저 받지 못했어요. 그대로 올려 봅니다."
git add -A
if git diff --cached --quiet; then
  echo "✅ 깃허브: 바뀐 내용이 없어 올릴 것이 없습니다."
  exit 0
fi
git commit -q -m "$MSG" || fail "변경 내용을 기록하지 못했습니다. (git 사용자 이름·이메일 설정이 필요할 수 있어요)"
git push -q origin main || fail "깃허브로 보내지 못했습니다. (로그인 또는 권한 문제일 수 있어요: gh auth login)"
echo "✅ 깃허브 업로드 완료: $(git log -1 --pretty=%h) \"$MSG\""
