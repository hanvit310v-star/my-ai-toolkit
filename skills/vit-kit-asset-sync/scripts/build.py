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
  · 받아 온 스킬(원본 주소가 있는 것)에는 🔔 원본 업데이트 알림 규칙을 자동 삽입하고,
    check_updates.py 로 원본 최신 여부를 확인해 _reports/update-status.json 을 갱신 (실패해도 빌드는 계속)
  6. 📑 문서 동기화 점검 — 폴더 구조·문서 버전·변경 기록이 실제와 어긋나면 ⚠️ 로 알리고
     종료 코드 3 으로 끝남 (문서를 고친 뒤 다시 실행하면 통과 → 그다음에 깃허브 업로드)

사용법:
  python3 build.py <MY-AI-TOOLKIT 폴더 경로>          # 검사 + 생성
  python3 build.py <MY-AI-TOOLKIT 폴더 경로> --check  # 검사만 (파일을 바꾸지 않음)

외부 라이브러리가 필요 없습니다 (파이썬 기본 기능만 사용).
"""
import datetime
import hashlib
import json
import os
import re
import subprocess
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
NS_START, NS_END = "<!-- NOSKILL:START -->", "<!-- NOSKILL:END -->"          # files/ASSETS.md 안의 기록 표
NSD_START, NSD_END = "<!-- NOSKILL-DATA:START -->", "<!-- NOSKILL-DATA:END -->"  # 안내 스킬 본문 안 자리
NS_NONE = "_아직 없어요. 항상 지킬 규칙·지침 파일처럼 **넣기만 해도 저절로 적용되는 에셋**을 받으면(스킬로 만들지 않음) 여기에 나와요._"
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
        # '언제 쓰는지'로 쓰기: description 은 '~할 때'로 끝나야 함 (자동 실행 스킬은 예외)
        if meta.get("auto") != "true" and not core.endswith("때"):
            err.append("description 은 '언제 쓰는지'로 써야 함 — 끝이 '~할 때'여야 함 (예: '💻 긴 개발을 쪼개 시킬 때')")
        ko = meta.get("ko-name", "")
        if ko and not re.search(r"때( *\([^()]*\))?$", ko):
            err.append("metadata.ko-name('이럴 때 써요' 칸)은 사용자가 겪는 상황으로 쓰고 끝을 '~할 때'로 맺을 것 (끝에 (설치 안내) 같은 괄호는 허용)")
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
                "| 부르는 법 | 이럴 때 써요 | 원래 이름 | 이렇게 말해 보세요 | 준비물 | 주의 |", "|---|---|---|---|---|---|"]
        for s in group:
            m = s["meta"]
            org = m.get("origin", "")
            org = f"*{org}*" if org not in NO_ORIGIN else "—"
            out.append(f"| `/{s['name']}` | {m.get('ko-name','')} | {org} | \"{m.get('example','')}\" "
                       f"| {m.get('needs','') or '—'} | {m.get('limits','') or '—'} |")
        out.append("")
    out += check_snippet(shown)
    return "\n".join(out).rstrip()


SAFE_CHECK = re.compile(r"^[a-z0-9][a-z0-9._-]*( (--version|-version|version|-v|-V|doctor))$")


def check_snippet(shown):
    """기기 확인용 명령 모음 — metadata.check 중 '프로그램 이름 + 버전 확인' 모양만 안전하다고 보고 넣는다."""
    lines = []
    for s in shown:
        chk = (s["meta"].get("check") or "").strip()
        if chk and SAFE_CHECK.match(chk):
            lines.append(f"chk {s['name']} {chk}")
    if not lines:
        return []
    head = ["#### 🔍 기기 확인 명령 (빌드가 자동으로 채움 — 읽기만 하는 명령, 아무것도 설치하지 않음)", "",
            "```bash",
            'chk(){ n="$1"; shift; if ! command -v "$1" >/dev/null 2>&1; then echo "$n 🟡 $1 없음";'
            ' elif "$@" >/dev/null 2>&1; then echo "$n 🟢"; else echo "$n 🟡 점검 실패"; fi; }']
    return head + lines + ["```", ""]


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
    rows = ["| 분류 | 스킬 이름 (부르는 법) | 이럴 때 써요 | 이렇게 말해 보세요 | 원래 이름 | 버전 |",
            "|---|---|---|---|---|---|"]
    for cat, (emo, ko) in CATEGORIES.items():
        for s in [s for s in skills if s["meta"].get("category") == cat]:
            m = s["meta"]
            auto = " 🤖자동" if m.get("auto") == "true" else ""
            rows.append(f"| {emo} {ko} | `/{s['name']}`{auto} | {m.get('ko-name','')} | {m.get('example','')} "
                        f"| {m.get('origin','직접 만듦')} | {m.get('version','-')} |")
    return "\n".join(rows)


def noskill_rows(root):
    """files/ASSETS.md 의 '스킬이 아닌 에셋' 기록 표에서 데이터 줄만 꺼낸다."""
    path = os.path.join(root, "files", "ASSETS.md")
    if not os.path.isfile(path):
        return []
    m = re.search(re.escape(NS_START) + r"(.*?)" + re.escape(NS_END), open(path, encoding="utf-8").read(), re.S)
    rows = []
    for line in (m.group(1) if m else "").splitlines():
        line = line.strip()
        if not line.startswith("|") or set(line.replace("|", "").strip()) <= set("-: ") or line.startswith("| 이름 "):
            continue
        rows.append(line)
    return rows


def noskill_table(rows):
    if not rows:
        return NS_NONE
    return "\n".join(["| 이름 | 이럴 때 적용돼요 | 반영한 곳 | 원래 이름 |", "|---|---|---|---|"] + rows)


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


UP_START, UP_END = "<!-- VIT-UPDATE:START -->", "<!-- VIT-UPDATE:END -->"
UPDATE_NOTE = """> 🔔 **원본 업데이트 알림 규칙** (MY-AI-TOOLKIT 공통 · 빌드 때 자동으로 들어감 — 직접 고치지 말 것)
> 이 스킬로 **작업을 시작하기 전에** 원본이 새로워졌는지 조용히 한 번 확인합니다. (확인 때문에 작업을 막거나 늦추지 않습니다)
> 1. 툴킷 폴더가 보이면 `_reports/update-status.json`에서 `{name}` 항목을 읽습니다. 파일이 3일보다 오래됐거나 항목이 없고 python3도 쓸 수 있으면 `python3 <툴킷>/skills/vit-kit-asset-sync/scripts/check_updates.py <툴킷> {name}` 을 실행합니다. (몇 초, 실패하면 무시)
> 2. 툴킷 폴더가 안 보이거나 확인이 안 되면 **아무 말 없이** 넘어갑니다.
> 3. `update`가 `true`이면 본 작업 **앞에** 아래 한 줄 표를 보여 주고, 이어서 사용자 요청을 평소처럼 처리합니다. 같은 대화에서 두 번 알리지 않습니다. `false`·`null`이면 아무 말도 하지 않습니다.
>
> | 🔔 원본 업데이트 | |
> |---|---|
> | 스킬 | `/{name}` (지금 버전 → 원본 최신 버전) |
> | 바뀐 내용 | (`note` 한 줄) |
> | 업데이트하려면 | **툴킷 업데이트해줘** 라고 말하면 됩니다 (말하기 전에는 바꾸지 않습니다) |"""


def has_source(skill):
    m = skill["meta"]
    return m.get("origin", "") not in NO_ORIGIN and bool(m.get("source"))


def ensure_update_notice(skill):
    """받아 온 스킬에는 원본 업데이트 알림 규칙을 FAILSAFE 바로 아래에 넣고, 해당 없으면 지운다."""
    body = skill["body"]
    pat = re.compile(r"\n*" + re.escape(UP_START) + r".*?" + re.escape(UP_END) + r"\n*", re.S)
    if has_source(skill):
        block = f"{UP_START}\n{UPDATE_NOTE.replace('{name}', skill['name'])}\n{UP_END}"
        if pat.search(body):
            new_body = pat.sub(lambda _: "\n\n" + block + "\n\n", body, count=1)
        elif FS_END in body:
            new_body = body.replace(FS_END, FS_END + "\n\n" + block, 1)
        else:
            new_body = block + "\n\n" + body
    else:
        new_body = pat.sub("\n\n", body, count=1) if pat.search(body) else body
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


def run_update_check(root):
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_updates.py")
    try:
        r = subprocess.run([sys.executable, script, root], capture_output=True, text=True, timeout=120)
        print(r.stdout.rstrip())
    except Exception as e:
        print(f"   ➖ 원본 업데이트 확인을 건너뜀 ({type(e).__name__})")


_GIT_MODES = None


def _source_mode(full, rel):
    """zip 안 파일 권한. 맥·리눅스는 실제 파일 권한, 윈도우는 파일 권한이 없으므로
    깃에 기록된 실행 권한(100755)을 따른다 → 어느 컴퓨터에서 빌드해도 같은 zip이 나옴."""
    if os.name != "nt":
        return os.stat(full).st_mode & 0o777
    global _GIT_MODES
    if _GIT_MODES is None:
        _GIT_MODES = {}
        try:
            out = subprocess.run(["git", "ls-files", "-s"], capture_output=True, encoding="utf-8").stdout
            for line in out.splitlines():
                meta, _, path = line.partition("\t")
                _GIT_MODES[path] = meta.split()[0]
        except Exception:
            pass
    return 0o755 if _GIT_MODES.get("skills/" + rel) == "100755" else 0o644


def build_zip(skill, outdir):
    """Claude(웹·앱)용 zip: 맨 위에 스킬 폴더, SKILL.md 머리말은 name/description 만 남김.
    같은 내용이면 항상 같은 파일이 되도록(시간·순서 고정) 만든다 → 안 바뀐 스킬의 zip은 다시 올릴 필요가 없음."""
    zpath = os.path.join(outdir, skill["name"] + ".zip")

    def put(z, rel, data, mode=0o644):
        info = zipfile.ZipInfo(rel, date_time=(1980, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        info.external_attr = (mode & 0xFFFF) << 16
        z.writestr(info, data)

    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for base, dirs, files in os.walk(skill["dir"]):
            dirs.sort()
            for f in sorted(files):
                full = os.path.join(base, f)
                rel = os.path.relpath(full, os.path.dirname(skill["dir"])).replace(os.sep, "/")  # 윈도우의 \\ 를 / 로
                if rel == f"{skill['name']}/SKILL.md":
                    slim = (f"---\nname: {skill['name']}\ndescription: {yaml_str(skill['desc'])}\n---\n\n"
                            + skill["body"])
                    put(z, rel, slim)
                elif "__pycache__" not in rel and not f.startswith("."):
                    with open(full, "rb") as fh:
                        put(z, rel, fh.read(), _source_mode(full, rel))
    return zpath


FP_PATH = os.path.join("_reports", "docs-fingerprint.json")


def skill_fingerprint(skill_dir):
    """스킬 폴더 내용의 지문. 빌드가 자동으로 넣는 부분(알림 규칙·목록 표)은 빼고 계산."""
    h = hashlib.sha1()
    for base, dirs, files in os.walk(skill_dir):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for f in sorted(files):
            if f.startswith("."):
                continue
            full = os.path.join(base, f)
            data = open(full, "rb").read()
            if f == "SKILL.md":
                t = data.decode("utf-8")
                t = re.sub(re.escape(FS_START) + r".*?" + re.escape(FS_END), "", t, flags=re.S)
                t = re.sub(re.escape(CAT_START) + r".*?" + re.escape(CAT_END), "", t, flags=re.S)
                data = t.encode("utf-8")
            h.update(os.path.relpath(full, skill_dir).encode("utf-8"))
            h.update(data)
    return h.hexdigest()[:12]


def docs_sync_check(root, skills):
    """문서가 실제 폴더·버전과 어긋났는지 점검한다. (고치지는 않고 ⚠️ 목록과 현재 지문만 돌려줌)"""
    warns = []
    md_path = os.path.join(root, "MY-AI-TOOLKIT.md")
    if not os.path.isfile(md_path):
        return ["MY-AI-TOOLKIT.md 가 없음"], None
    md = open(md_path, encoding="utf-8").read()

    # 1) 폴더 구조(4번)에 최상위 폴더·파일이 모두 적혀 있는지
    m = re.search(r"## 4\..*?```(.*?)```", md, re.S)
    if not m:
        warns.append("MY-AI-TOOLKIT.md 에 '4. 폴더 구조' 코드 블록이 없음")
    else:
        tree = m.group(1)
        for entry in sorted(os.listdir(root)):
            if entry.startswith(".") and entry != ".claude-plugin":  # .git·.DS_Store 같은 숨김 항목은 제외
                continue
            if entry == "__pycache__" or entry.rstrip("\r") == "Icon":  # 맥 폴더 아이콘 숨김 파일('Icon\r')은 제외
                continue
            if entry not in tree:
                warns.append(f"폴더 구조(4번)에 '{entry}' 가 없음 → MY-AI-TOOLKIT.md 4번·README.md 를 고치세요")

    # 1.5) files/ 안의 파일이 '스킬이 아닌 에셋' 기록장(files/ASSETS.md)에 적혀 있는지
    fdir = os.path.join(root, "files")
    if os.path.isdir(fdir):
        ns_text = "\n".join(noskill_rows(root))
        for f in sorted(os.listdir(fdir)):
            if f in ("README.md", "ASSETS.md") or f.startswith("."):
                continue
            if f not in ns_text:
                warns.append(f"files/{f} 가 '스킬이 아닌 에셋' 기록장(files/ASSETS.md)에 없음 → 한 줄 추가하세요")

    # 2) 문서 버전에 맞는 변경 기록 줄이 있는지
    mv = re.search(r"\|\s*문서 버전\s*\|\s*([0-9]+\.[0-9]+)", md)
    ver = mv.group(1) if mv else None
    if not ver:
        warns.append("MY-AI-TOOLKIT.md 에 '문서 버전' 줄이 없음")
    elif not re.search(r"\|\s*[0-9-]+\s*\|\s*" + re.escape(ver) + r"\s*:", md):
        warns.append(f"문서 버전 {ver} 에 해당하는 변경 기록 줄(`| 날짜 | {ver}: 내용 |`)이 5번에 없음")

    # 3) 스킬 내용이 바뀌었는데 문서 버전이 그대로인지 (마지막으로 점검을 통과했을 때와 비교)
    cur = {"doc_version": ver, "skills": {s["name"]: skill_fingerprint(s["dir"]) for s in skills}}
    fp_file = os.path.join(root, FP_PATH)
    if os.path.isfile(fp_file):
        try:
            old = json.load(open(fp_file, encoding="utf-8"))
        except ValueError:
            old = {}
        if ver and old.get("doc_version") == ver:
            old_sk = old.get("skills", {})
            diff = sorted({n for n in cur["skills"] if old_sk.get(n) != cur["skills"][n]} | (set(old_sk) - set(cur["skills"])))
            if diff:
                warns.append(f"스킬이 바뀌었는데({', '.join(diff)}) 문서 버전({ver})이 그대로임 → 문서 버전을 올리고 변경 기록에 한 줄 추가")
    return warns, cur


def save_fingerprint(root, cur):
    path = os.path.join(root, FP_PATH)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    json.dump(cur, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(path, "a", encoding="utf-8").write("\n")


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
        warns, _ = docs_sync_check(root, skills)
        for w in warns:
            print("⚠️  문서 동기화:", w)
        return

    # 0) 모든 스킬에 작동 실패 알림 규칙
    changed = [s["name"] for s in skills if ensure_failsafe(s)]
    if changed:
        print("🚨 작동 실패 알림 규칙 삽입·갱신:", ", ".join(changed))

    changed = [s["name"] for s in skills if ensure_update_notice(s)]
    if changed:
        print("🔔 원본 업데이트 알림 규칙 삽입·갱신:", ", ".join(changed))

    # 1) 안내 스킬 목록
    guide = next((s for s in skills if s["name"] == GUIDE), None)
    if guide:
        inject_catalog(guide, catalog_table(skills, today))
        print("📋 안내 스킬 본문의 목록 표 갱신")
        ns_rows = noskill_rows(root)
        gpath = os.path.join(guide["dir"], "SKILL.md")
        if replace_block(gpath, NSD_START, NSD_END, noskill_table(ns_rows)):
            guide["body"] = parse_frontmatter(open(gpath, encoding="utf-8").read())[1]
            print(f"🧭 안내 스킬 본문에 '스킬이 아닌 에셋' {len(ns_rows)}개 반영")
        else:
            print(f"⚠️  안내 스킬에 '스킬이 아닌 에셋' 자리({NSD_START})가 없음")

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

    # 3.5) 폴더만 열어도 켜지게: .claude/skills 에 skills/ 의 진짜 복사본을 둠
    #      (바로가기는 깃허브 ZIP으로 받으면 깨져서 복사본으로 만든다. 항상 skills/ 와 똑같이 맞춤)
    import shutil
    cdir = os.path.join(root, ".claude", "skills")
    os.makedirs(os.path.join(root, ".claude"), exist_ok=True)
    if os.path.islink(cdir):
        os.unlink(cdir)
    elif os.path.isdir(cdir):
        shutil.rmtree(cdir)
    shutil.copytree(os.path.join(root, "skills"), cdir,
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    print(f"📂 .claude/skills 복사본 갱신 (폴더만 열어도 Code 탭에서 켜짐)")

    # 4) md / README 표
    table = table_md(skills)
    for fname in ["MY-AI-TOOLKIT.md", "README.md"]:
        ok = replace_block(os.path.join(root, fname), "<!-- CATALOG:START -->", "<!-- CATALOG:END -->", table)
        ok2 = replace_block(os.path.join(root, fname), "<!-- COUNT:START -->", "<!-- COUNT:END -->",
                            f"{len(skills)}개 (마지막 빌드 {today})", inline=True)
        print(f"📝 {fname} 표 갱신" if ok else f"⚠️  {fname} 에 표 자리(CATALOG 표시)가 없음")
        replace_block(os.path.join(root, fname), NS_START, NS_END, noskill_table(noskill_rows(root)))

    # 4.5) 받아 온 스킬의 원본 업데이트 확인 (인터넷이 안 돼도 빌드는 계속)
    print("\n🔔 원본 업데이트 확인")
    run_update_check(root)

    # 5) 문서 동기화 점검 (어긋나면 ⚠️ 를 알리고, 고친 뒤 다시 빌드할 때까지 실패로 끝냄)
    warns, cur = docs_sync_check(root, skills)
    print("\n📑 문서 동기화 점검")
    if warns:
        for w in warns:
            print("   ⚠️ ", w)
        print("   → 위 ⚠️ 를 모두 고친 뒤 build.py 를 다시 실행하세요. (고치기 전에는 깃허브에 올리지 않습니다)")
    else:
        print("   ✅ 문서(폴더 구조·문서 버전·변경 기록)가 현재 상태와 맞음")
        save_fingerprint(root, cur)

    print("\n🎉 빌드 완료" if not warns else "\n🟡 빌드는 끝났지만 문서 점검 ⚠️ 가 남아 있어요")
    for s in skills:
        print(f"   /{s['name']:<28} {s['meta'].get('ko-name','')}")
    if warns:
        sys.exit(3)


if __name__ == "__main__":
    main()
