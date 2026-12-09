# MY-AI-TOOLKIT (Claude Code 자동 안내)

이 폴더는 조한빛의 AI 도구 모음입니다. **작업 전에 `MY-AI-TOOLKIT.md`를 먼저 읽고 따르세요.**

핵심 규칙:
- 이 툴킷의 모든 에셋은 `vit-분류-대상-동작` 이름의 스킬이며 `skills/` 안에 있습니다.
- 사용자가 스킬·플러그인·AI용 파일을 주면 **묻지 말고 자동으로** `skills/vit-kit-asset-sync/SKILL.md` 절차를 따르고, 새 에셋에는 **반드시 `vit-` 이름을 자동으로** 붙입니다.
- "내 스킬 뭐 있어?"에는 `skills/vit-all-skills-guide/SKILL.md` 형식으로 답합니다.
- 툴킷과 관련된 건 **무엇이든(문서·규칙만 고치는 경우 포함)** 바꾼 뒤에는 항상 `python3 skills/vit-kit-asset-sync/scripts/build.py .` 를 실행하고, 통과하면 **묻지 말고** `bash skills/vit-kit-asset-sync/scripts/push.sh . "바꾼 내용 한 줄"` 로 깃허브에 올립니다.
- **문서 자동 최신화**: 스킬 추가·삭제·이름 변경, 폴더 구조, 규칙, 등록 방법이 바뀌면 `README.md`, `MY-AI-TOOLKIT.md`(규칙·폴더 구조·문서 버전·변경 기록), 이 `CLAUDE.md`, 관련 `SKILL.md`를 **사용자가 말하지 않아도 함께** 맞춰 고칩니다. 같은 내용은 모든 문서에서 같은 말로 맞춥니다. build.py 끝의 `📑 문서 동기화 점검` ⚠️가 있으면 모두 해결한 뒤 올립니다. (표·개수는 build.py가 자동)
- **새 기기·새 계정 자동 등록**: 이 폴더를 처음 쓰는 환경이면 지금 켜져 있는 `vit-` 스킬과 `skills/`를 비교해, **등록 안 된 스킬(`vit-kit-asset-sync` 포함)은 묻지 말고 저장 카드로 띄웁니다.** 사용자는 카드의 **저장**만 누르면 됩니다. (절차: asset-sync 6단계)
- 사용자에게는 한국어로, 쉬운 말로 보고합니다.
