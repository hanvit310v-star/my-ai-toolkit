# MY-AI-TOOLKIT (Claude Code 자동 안내)

이 폴더는 조한빛의 AI 도구 모음입니다. **작업 전에 `MY-AI-TOOLKIT.md`를 먼저 읽고 따르세요.**

핵심 규칙:
- 이 툴킷의 모든 에셋은 `vit-분류-대상-동작` 이름의 스킬이며 `skills/` 안에 있습니다.
- 사용자가 스킬·플러그인·AI용 파일을 주면 **묻지 말고 자동으로** `skills/vit-kit-asset-sync/SKILL.md` 절차를 따르고, 새 에셋에는 **반드시 `vit-` 이름을 자동으로** 붙입니다.
- "내 스킬 뭐 있어?"에는 `skills/vit-all-skills-guide/SKILL.md` 형식으로 답합니다.
- 파일을 바꾼 뒤에는 항상 `python3 skills/vit-kit-asset-sync/scripts/build.py .` 를 실행하고, 통과하면 **묻지 말고** `bash skills/vit-kit-asset-sync/scripts/push.sh . "바꾼 내용 한 줄"` 로 깃허브에 올립니다.
- 사용자에게는 한국어로, 쉬운 말로 보고합니다.
