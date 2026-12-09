#!/usr/bin/env python3
"""
MY-AI-TOOLKIT 빌드 스크립트 (vit-kit-asset-sync 전용)

하는 일 (사람 손 없이 전부 자동):
  1. skills/ 안의 모든 스킬이 vit- 이름 규칙을 지키는지 검사
  2. 안내 스킬(vit-all-skills-guide)의 SKILL.md 안에 최신 목록 표를 자동 삽입 (한 파일이라 저장 카드로 등록 가능)
  · 설명 끝에 (원래 이름) 을 자동으로 붙임 — 예: "🧰 필요한 스킬 찾아서 추천 (find-skills)"
  3. Claude(웹·앱) 업로드용 zip을 claude-ai/ 에 새로 만들기
  4. Claude Code 플러그인 설정(.claude-plugin/marketplace.json)의 스킬 목록 갱신
  5. MY-AI-TOOLKIT.md 와 README.md 의 자동 목록 표 갱신

사용법:
  python3 build.py <MY-AI-TOOLKIT 폴더 경로>          # 검사 + 생성
  python3 build.py <MY-AI-TOOLKIT 폴더 경로> --check  # 검사만 (파일을 바꾸지 않음)

외부 라이브러리가 필요 없습니다 (파이썬 기본 기능만 사용).
"""
import datetime
import json
import os
import re
import sys
import zipfile

PREFIX = "vit-"
CATEGORIES = {
    # 접두어: (이모지, 한글 이름)
    "all": ("📋", "전체 안내"),   # 안내 스킬 전용 — 이름순으로 맨 앞에 오도록 'all'
    "design": ("🎨", "디자인"),
    "web": ("🌐", "웹·브라우저"),
    "doc": ("📄", "문서·글쓰기"),
    "data": ("📊", "데이터"),
    "dev": ("💻", "개발"),
    "work": ("⚡", "업무 자동화"),
    "kit": ("🧰", "툴킷 관리"),
}
VERBS = {"make", "check", "fix", "find", "auto", "convert", "guide", "sync"}
DESC_GOAL, DESC_MAX = 20, 25  # 설명: 평균 20자 이내, 최대 25자
NAME_RE = re.compile(r"^vit-[a-z0-9]+(-[a-z0-9]+)+$")
REQUIRED_META = ["ko-name", "category", "example"]
GUIDE = "vit-all-skills-guide"
CAT_START, CAT_END = "<!-- CATALOG-DATA:START -->", "<!-- CATALOG-DATA:END -->"
NO_ORIGIN = {"", "직접 만듦"}
FS_START, FS_END = "<!-- VIT-FAILSAFE:START -->", "<!-- VIT-FAILSAFE:END -->"
FAILSAFE = """> 🚨 **작동 실패 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬을 따르다가 필요한 프로그램·파일·연결이 없거나, 명령이 실패하거나, 지금 환경에서 안 되는 기능이 필요하면:
> 1. **성공한 척하거나 말없이 다른 방법으로 넘어가지 말고** 그 자리에서 멈춥니다.
> 2. 아래 형식 그대로 알립니다. 원인은 쉬운 말 한 문장으로 쓰고, 오류 원문을 그대로 붙이지 않습니다.
>
> | 🚨 스킬 작동 알림 | |
> |---|---|
> | 스킬 | `/{name}` |
> | 상태 | 🔴 작동 안 함 / 🟡 일부만 작동 |
> | 원인 | (쉬운 말 한 문장) |
> | 해결 방법 | 1. … 2. … |
> | 지금 할 수 있는 것 | (대신 해 줄 수 있는 일, 없으면 없음) |
>
> 3. 끝에 "전체 상태는 **스킬 점검해줘** 라고 말하면 확인할 수 있어요." 를 붙입니다.
> 4. 툴킷 폴더에 쓸 수 있으면 `_reports/issues.md` 에 `| 날짜 | /{name} | 상태 | 원인 |` 한 줄을 추가합니다."""


def parse_frontmatter(text):
    """SKILL.md 맨 위 --- 사이를 읽는다. 1단계 key: value 와 metadata 아래 2단계만 지원."""
    if not text.startswith("---"):
        raise ValueError("SKILL.md 가 --- 로 시작하지 않음")
    end = text.find("\n---", 3)
    if end < 0:
        raise ValueError("SKILL.md 머리말(---)이 닫히지 않음")
    head = text[3:end].strip("\n")
    body = text[end + 4:].lstrip("\n")
    data, meta, in_meta = {}, {}, False
    for line in head.splitlines():
        if not line.strip():
            continue
        if line.startswith("  ") and in_meta:
            k, _, v = line.strip().partition(":")
            meta[k.strip()] = unquote(v.strip())
            continue
        in_meta = False
        k, _, v = line.partition(":")
        k, v = k.strip(), v.strip()
        if k == "metadata" and v == "":
            in_meta = True
            continue
        data[k] = unquote(v)
    data["metadata"] = meta
    return data, body


def unquote(v):
    if len(v) >= 2 and v[0] == v[-1] == '"':
        try:
            return json.loads(v)
        except ValueError:
            return v[1:-1]
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1].replace("''", "'")
    return v


def yaml_str(v):
    return json.dumps(v, ensure_ascii=False)


def fix_description(path, new_desc):
    text = open(path, encoding="utf-8").read()
    text = re.sub(r"^description: .*$", lambda _: "description: " + yaml_str(new_desc), text, count=1, flags=re.M)
    open(path, "w", encoding="utf-8").write(text)


def load_skills(root):
    skills, errors = [], []
    sdir = os.path.join(root, "skills")
    for folder in sorted(os.listdir(sdir)):
        path = os.path.join(sdir, folder, "SKILL.md")
        if not os.path.isfile(path):
            continue
        try:
            fm, body = parse_frontmatter(open(path, encoding="utf-8").read())
        except ValueError as e:
            errors.append(f"{folder}: {e}")
            continue
        name, desc, meta = fm.get("name", ""), fm.get("description", ""), fm["metadata"]
        err = []
        if name != folder:
            err.append(f"폴더 이름({folder})과 name({name})이 다름")
        if not NAME_RE.match(name):
            err.append("이름은 vit-분류-대상-동작 형식의 영어 소문자·숫자·하이픈이어야 함")
        if len(name) > 64:
            err.append("이름이 64자를 넘음")
        parts = name.split("-")
        if len(parts) >= 2 and parts[1] not in CATEGORIES:
            err.append(f"분류 '{parts[1]}'는 허용 목록에 없음: {', '.join(CATEGORIES)}")
        if len(parts) < 4:
            err.append("이름은 최소 vit-분류-대상-동작 4부분이어야 함")
        if len(parts) >= 4 and parts[-1] not in VERBS:
            err.append(f"마지막 단어(동작) '{parts[-1]}'는 정해진 동사가 아님: {', '.join(sorted(VERBS))}")
        if not desc:
            err.append("description 이 비어 있음")
        cat_emoji = CATEGORIES.get(parts[1], ("", ""))[0] if len(parts) >= 2 else ""
        origin = meta.get("origin", "")
        suffix = f" ({origin})" if origin not in NO_ORIGIN else ""
        core = desc[: -len(suffix)] if suffix and desc.endswith(suffix) else re.sub(r" \([^()]*\)$", "", desc)
        want = core + suffix
        if desc != want:  # 설명 끝 (원래 이름) 자동 보정
            fix_description(os.path.join(sdir, folder, "SKILL.md"), want)
            print(f"   🏷️  {folder}: 설명 끝에 원래 이름 표기 → {want}")
            desc = want
        if len(core) > DESC_MAX:
            err.append(f"description 이 {len(core)}자 — {DESC_MAX}자 이하로 줄일 것 (목표 {DESC_GOAL}자 안팎, 원래 이름 표기 제외)")
        elif len(core) > DESC_GOAL + 2:
            print(f"   💬 {folder}: 설명 {len(core)}자 — 목표({DESC_GOAL}자 안팎)보다 김")
        if cat_emoji and not desc.startswith(cat_emoji + " "):
            err.append(f"description 은 분류 이모지 '{cat_emoji} ' 로 시작해야 함 (예: '{cat_emoji} 핵심 동작')")
        if re.search(r"[A-Za-z]{4,}", core):
            err.append("description 은 한국어로만 짧게 (영어 문장 금지)")
        for k in REQUIRED_META:
            if not meta.get(k):
                err.append(f"metadata.{k} 가 없음")
        if meta.get("category") and len(parts) >= 2 and meta["category"] != parts[1]:
            err.append("metadata.category 가 이름의 분류와 다름")
        if err:
            errors.extend(f"{folder}: {e}" for e in err)
        skills.append({"name": name, "desc": desc, "meta": meta, "body": body,
                       "dir": os.path.join(sdir, folder)})
    return skills, errors


def catalog_table(skills, today):
    """안내 스킬 본문에 들어갈 목록 (분류별 표)."""
    shown = [s for s in skills if s["meta"].get("auto") != "true"]  # 자동 실행 스킬은 안내에서 숨김
    out = [f"_마지막 갱신: {today} · 스킬 {len(shown)}개 (자동 실행 스킬 {len(skills) - len(shown)}개는 숨김)_", ""]
    for cat, (emo, ko) in CATEGORIES.items():
        group = [s for s in shown if s["meta"].get("category") == cat]
        if not group:
            continue
        out += [f"#### {emo} {ko} ({len(group)})", "",
                "| 부르는 법 | 하는 일 | 원래 이름 | 이렇게 말해 보세요 | 주의 |", "|---|---|---|---|---|"]
        for s in group:
            m = s["meta"]
            org = m.get("origin", "")
            org = f"*{org}*" if org not in NO_ORIGIN else "—"
            out.append(f"| `/{s['name']}` | {m.get('ko-name','')} | {org} | \"{m.get('example','')}\" "
                       f"| {m.get('limits','') or '—'} |")
        out.append("")
    return "\n".join(out).rstrip()


def inject_catalog(skill, content):
    path = os.path.join(skill["dir"], "SKILL.md")
    text = open(path, encoding="utf-8").read()
    pat = re.compile(re.escape(CAT_START) + r".*?" + re.escape(CAT_END), re.S)
    if not pat.search(text):
        raise SystemExit(f"{skill['name']}: 목록 자리({CAT_START})가 없음")
    text = pat.sub(lambda _: f"{CAT_START}\n{content}\n{CAT_END}", text)
    open(path, "w", encoding="utf-8").write(text)
    skill["body"] = parse_frontmatter(text)[1]


def catalog_md(skills, today):
    lines = [
        "# 🧰 VIT TOOLKIT 목록 (자동 생성 — 직접 고치지 말 것)",
        "",
        f"- 마지막 생성: {today}",
        f"- 스킬 수: {len(skills)}개",
        "",
    ]
    for cat, (emo, ko) in CATEGORIES.items():
        group = [s for s in skills if s["meta"].get("category") == cat]
        if not group:
            continue
        lines += [f"## {emo} {ko} ({len(group)})", ""]
        for s in group:
            m = s["meta"]
            lines += [
                f"### /{s['name']}",
                f"- ko-name: {m.get('ko-name','')}",
                f"- summary: {s['desc']}",
                f"- example: {m.get('example','')}",
                f"- needs: {m.get('needs','없음')}",
                f"- check: {m.get('check','없음')}",
                f"- limits: {m.get('limits','없음')}",
                f"- origin: {m.get('origin','직접 만듦')}",
                f"- version: {m.get('version','-')}",
                "",
            ]
    return "\n".join(lines)


def table_md(skills):
    rows = ["| 분류 | 스킬 이름 (부르는 법) | 하는 일 | 이렇게 말해 보세요 | 원래 이름 | 버전 |",
            "|---|---|---|---|---|---|"]
    for cat, (emo, ko) in CATEGORIES.items():
        for s in [s for s in skills if s["meta"].get("category") == cat]:
            m = s["meta"]
            auto = " 🤖자동" if m.get("auto") == "true" else ""
            rows.append(f"| {emo} {ko} | `/{s['name']}`{auto} | {m.get('ko-name','')} | {m.get('example','')} "
                        f"| {m.get('origin','직접 만듦')} | {m.get('version','-')} |")
    return "\n".join(rows)


def replace_block(path, start, end, content, inline=False):
    if not os.path.isfile(path):
        return False
    text = open(path, encoding="utf-8").read()
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pat.search(text):
        return False
    sep = "" if inline else "\n"
    text = pat.sub(lambda _: f"{start}{sep}{content}{sep}{end}", text)
    open(path, "w", encoding="utf-8").write(text)
    return True


def ensure_failsafe(skill):
    """모든 스킬 본문 맨 위에 작동 실패 알림 규칙을 넣거나 최신 내용으로 바꾼다."""
    block = f"{FS_START}\n{FAILSAFE.replace('{name}', skill['name'])}\n{FS_END}"
    body = skill["body"]
    pat = re.compile(re.escape(FS_START) + r".*?" + re.escape(FS_END), re.S)
    new_body = pat.sub(lambda _: block, body) if pat.search(body) else block + "\n\n" + body
    if new_body != body:
        path = os.path.join(skill["dir"], "SKILL.md")
        text = open(path, encoding="utf-8").read()
        head = text[: len(text) - len(body)] if text.endswith(body) else None
        if head is None:
            raise SystemExit(f"{skill['name']}: SKILL.md 본문 위치를 찾지 못함")
        open(path, "w", encoding="utf-8").write(head + new_body)
        skill["body"] = new_body
        return True
    return False


def build_zip(skill, outdir):
    """Claude(웹·앱)용 zip: 맨 위에 스킬 폴더, SKILL.md 머리말은 name/description 만 남김."""
    zpath = os.path.join(outdir, skill["name"] + ".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(skill["dir"]):
            for f in sorted(files):
                full = os.path.join(base, f)
                rel = os.path.relpath(full, os.path.dirname(skill["dir"]))
                if rel == f"{skill['name']}/SKILL.md":
                    slim = (f"---\nname: {skill['name']}\ndescription: {yaml_str(skill['desc'])}\n---\n\n"
                            + skill["body"])
                    z.writestr(rel, slim)
                elif "__pycache__" not in rel and not f.startswith("."):
                    z.write(full, rel)
    return zpath


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    root = os.path.abspath(sys.argv[1])
    check_only = "--check" in sys.argv
    today = datetime.date.today().isoformat()

    skills, errors = load_skills(root)
    print(f"🔍 스킬 {len(skills)}개 검사")
    if errors:
        print("❌ 규칙 위반:")
        for e in errors:
            print("   -", e)
        sys.exit(2)
    print("✅ 모든 스킬이 vit- 규칙을 지킴")
    if check_only:
        missing = [s["name"] for s in skills if FS_START not in s["body"]]
        if missing:
            print("⚠️  작동 실패 알림 규칙이 아직 없는 스킬:", ", ".join(missing), "(빌드하면 자동으로 들어감)")
        return

    # 0) 모든 스킬에 작동 실패 알림 규칙
    changed = [s["name"] for s in skills if ensure_failsafe(s)]
    if changed:
        print("🚨 작동 실패 알림 규칙 삽입·갱신:", ", ".join(changed))

    # 1) 안내 스킬 목록
    guide = next((s for s in skills if s["name"] == GUIDE), None)
    if guide:
        inject_catalog(guide, catalog_table(skills, today))
        print("📋 안내 스킬 본문의 목록 표 갱신")

    # 2) Claude 업로드용 zip
    outdir = os.path.join(root, "claude-ai")
    os.makedirs(outdir, exist_ok=True)
    keep = {s["name"] + ".zip" for s in skills}
    for f in os.listdir(outdir):
        if f.endswith(".zip") and f not in keep:
            os.replace(os.path.join(outdir, f), os.path.join(outdir, f + ".old"))
            print(f"🗑️  옛 zip 표시: {f} → {f}.old (지워도 됨)")
    for s in skills:
        build_zip(s, outdir)
    print(f"📦 zip {len(skills)}개 생성 → claude-ai/")

    # 3) Claude Code 플러그인 목록
    mpath = os.path.join(root, ".claude-plugin", "marketplace.json")
    if os.path.isfile(mpath):
        mk = json.load(open(mpath, encoding="utf-8"))
        mk["plugins"][0]["skills"] = [f"./skills/{s['name']}" for s in skills]
        json.dump(mk, open(mpath, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
        open(mpath, "a", encoding="utf-8").write("\n")
        print("🔌 플러그인 설정 갱신")

    # 4) md / README 표
    table = table_md(skills)
    for fname in ["MY-AI-TOOLKIT.md", "README.md"]:
        ok = replace_block(os.path.join(root, fname), "<!-- CATALOG:START -->", "<!-- CATALOG:END -->", table)
        ok2 = replace_block(os.path.join(root, fname), "<!-- COUNT:START -->", "<!-- COUNT:END -->",
                            f"{len(skills)}개 (마지막 빌드 {today})", inline=True)
        print(f"📝 {fname} 표 갱신" if ok else f"⚠️  {fname} 에 표 자리(CATALOG 표시)가 없음")

    print("\n🎉 빌드 완료")
    for s in skills:
        print(f"   /{s['name']:<28} {s['meta'].get('ko-name','')}")


if __name__ == "__main__":
    main()
