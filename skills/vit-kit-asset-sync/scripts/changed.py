#!/usr/bin/env python3
"""
깃허브에 '올려야 할 파일'만 골라 주는 도구 (vit-kit-asset-sync 전용)

사용법:
  python3 changed.py <툴킷 폴더>          # 마지막으로 올린 뒤 바뀐 파일 목록 (폴더별)
  python3 changed.py <툴킷 폴더> --mark   # 방금 올린 상태를 기록 (업로드를 끝낸 뒤 한 번)

- 마지막 업로드 기록은 `_reports/upload-manifest.json` 에 있습니다. (이 컴퓨터에만 두고 깃허브에는 올리지 않음)
- 기록이 없으면(새 기기) 모든 파일을 '확인 필요'로 보여 줍니다.
- 저장 카드가 필요한 스킬도 함께 알려 줍니다. (스킬이 바뀌면 목록 스킬 `vit-all-skills-guide`도 항상)
외부 라이브러리가 필요 없습니다.
"""
import hashlib
import json
import os
import sys

SKIP_DIRS = {".git", "__pycache__", "_inbox", "node_modules"}
SKIP_FILES = {".DS_Store", "upload-manifest.json", "update-status.json"}  # 기록 자신·확인할 때마다 바뀌는 파일은 제외
MANIFEST = os.path.join("_reports", "upload-manifest.json")
GUIDE = "vit-all-skills-guide"


def scan(root):
    out = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f in SKIP_FILES or f.endswith(".pyc") or f.endswith(".old"):
                continue
            p = os.path.join(base, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            with open(p, "rb") as fh:
                out[rel] = hashlib.sha256(fh.read()).hexdigest()
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    root = os.path.abspath(sys.argv[1])
    mpath = os.path.join(root, MANIFEST)
    cur = scan(root)
    if "--mark" in sys.argv:
        os.makedirs(os.path.dirname(mpath), exist_ok=True)
        with open(mpath, "w", encoding="utf-8") as fh:
            json.dump(cur, fh, ensure_ascii=False, indent=0, sort_keys=True)
        print(f"📌 업로드 상태를 기록했어요 ({len(cur)}개 파일)")
        return
    try:
        old = json.load(open(mpath, encoding="utf-8"))
        known = True
    except (OSError, ValueError):
        old, known = {}, False
    added = sorted(p for p in cur if p not in old)
    modified = sorted(p for p in cur if p in old and old[p] != cur[p])
    deleted = sorted(p for p in old if p not in cur)
    if not known:
        print("ℹ️  업로드 기록이 없어요(새 기기). 아래는 전부 '확인 필요'입니다 — 깃허브와 비교해 다른 것만 올리세요.")
    changed = added + modified
    if not changed and not deleted:
        print("✅ 올릴 파일이 없어요. (마지막 업로드와 같음)")
        return
    groups = {}
    for p in changed:
        groups.setdefault(os.path.dirname(p) or ".", []).append(os.path.basename(p))
    print(f"📤 올릴 파일 {len(changed)}개 · 폴더 {len(groups)}곳 (업로드 주소: …/upload/main/<폴더>)")
    for d in sorted(groups):
        print(f"  {d}/  ←  {', '.join(groups[d])}")
    if deleted:
        print(f"🗑️  지울 파일 {len(deleted)}개 (…/delete/main/<경로>): " + ", ".join(deleted))
    skills = sorted({p.split("/")[1] for p in changed + deleted if p.startswith("skills/") and p.count("/") >= 2})
    card = [s for s in skills if os.path.isfile(os.path.join(root, "skills", s, "SKILL.md"))
            and any(p.startswith(f"skills/{s}/SKILL.md") for p in changed)]
    if card and GUIDE not in card:
        card.append(GUIDE)  # 스킬이 바뀌면 목록 스킬도 항상
    if any(p.startswith("skills/") and p.endswith("/SKILL.md") for p in added + deleted) and GUIDE not in card:
        card.append(GUIDE)
    if card:
        print("🃏 저장 카드가 필요한 스킬: " + ", ".join(f"/{c}" for c in card)
              + "  (이미 등록된 스킬은 바뀐 부분만 담는 '수정' 카드로, 새 스킬은 전체로)")
    print("➡️  다 올린 뒤: python3 changed.py <툴킷 폴더> --mark")


if __name__ == "__main__":
    main()
