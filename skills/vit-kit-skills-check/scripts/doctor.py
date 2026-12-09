#!/usr/bin/env python3
"""
MY-AI-TOOLKIT 스킬 점검 (vit-kit-skills-check 전용)

각 vit- 스킬을 점검해 🟢 정상 / 🟡 주의 / 🔴 문제 로 보고합니다.
  1. 형식  : SKILL.md 머리말, 이름 규칙, 설명 길이
  2. 파일  : 본문에 적힌 references/ scripts/ 파일이 실제로 있는지
  3. 프로그램: metadata.check 명령으로 필요한 프로그램이 깔려 있는지
  4. 제한  : metadata.limits 에 적힌 알려진 제한
  5. 알림 규칙: 작동 실패 알림 규칙(VIT-FAILSAFE)이 들어 있는지

사용법:
  python3 doctor.py <MY-AI-TOOLKIT 폴더>          # 점검 + _reports/health.md 저장
  python3 doctor.py <MY-AI-TOOLKIT 폴더> --no-save
  python3 doctor.py <스킬 폴더 하나>               # 그 스킬만 점검 (툴킷 폴더가 없을 때)

외부 라이브러리가 필요 없습니다.
"""
import datetime
import json
import os
import platform
import re
import shlex
import shutil
import subprocess
import sys

NAME_RE = re.compile(r"^vit-[a-z0-9]+(-[a-z0-9]+){2,}$")
CATEGORIES = {"all", "design", "web", "doc", "data", "dev", "work", "kit"}
FS_START = "<!-- VIT-FAILSAFE:START -->"
REF_RE = re.compile(r"(?<![\w/.-])((?:references|scripts|assets|templates)/[\w./-]+\.\w+)")


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] == '"':
        try:
            return json.loads(v)
        except ValueError:
            return v[1:-1]
    if len(v) >= 2 and v[0] == v[-1] == "'":
        return v[1:-1]
    return v


def parse(text):
    if not text.startswith("---"):
        return None, None, "SKILL.md가 --- 로 시작하지 않음"
    end = text.find("\n---", 3)
    if end < 0:
        return None, None, "머리말(---)이 닫히지 않음"
    data, meta, in_meta = {}, {}, False
    for line in text[3:end].splitlines():
        if not line.strip():
            continue
        if line.startswith("  ") and in_meta:
            k, _, v = line.strip().partition(":")
            meta[k.strip()] = unquote(v)
            continue
        in_meta = False
        k, _, v = line.partition(":")
        if k.strip() == "metadata" and not v.strip():
            in_meta = True
            continue
        data[k.strip()] = unquote(v)
    data["metadata"] = meta
    return data, text[end + 4:], None


def run_check(cmd):
    """필요한 프로그램이 있는지 확인. (성공여부, 짧은 결과)"""
    try:
        parts = shlex.split(cmd)
    except ValueError:
        return False, "점검 명령 형식 오류"
    if not parts or shutil.which(parts[0]) is None:
        return False, f"`{parts[0] if parts else cmd}` 프로그램이 이 환경에 없음"
    try:
        r = subprocess.run(parts, capture_output=True, text=True, timeout=30)
    except subprocess.TimeoutExpired:
        return False, "점검 명령이 30초 안에 끝나지 않음"
    out = (r.stdout or r.stderr).strip().splitlines()
    return r.returncode == 0, (out[0][:60] if out else f"종료 코드 {r.returncode}")


def check_skill(sdir):
    name = os.path.basename(os.path.normpath(sdir))
    path = os.path.join(sdir, "SKILL.md")
    items = []  # (level, 항목, 내용, 해결)
    if not os.path.isfile(path):
        return name, [("🔴", "형식", "SKILL.md 파일이 없음", "스킬 폴더를 다시 받아 오기 (`툴킷 업데이트해줘`)")]
    data, body, err = parse(open(path, encoding="utf-8").read())
    if err:
        return name, [("🔴", "형식", err, "`툴킷 정리해줘` 로 다시 빌드")]
    meta = data["metadata"]

    # 1 형식
    problems = []
    if data.get("name") != name:
        problems.append("폴더 이름과 name이 다름")
    if not NAME_RE.match(data.get("name", "")) or data.get("name", "-").split("-")[1] not in CATEGORIES:
        problems.append("vit-분류-대상-동작 규칙 위반")
    desc = data.get("description", "")
    origin = meta.get("origin", "")
    core = desc[: -len(f" ({origin})")] if origin and desc.endswith(f" ({origin})") else desc
    if len(core) > 25:
        problems.append(f"설명이 {len(core)}자로 김 (20자 안팎 규칙, 원래 이름 표기 제외)")
    if not data.get("description"):
        problems.append("설명이 비어 있어 자동으로 켜지지 않음")
    if problems:
        items.append(("🔴", "형식", ", ".join(problems), "`툴킷 정리해줘` 로 이름·설명 고치기"))
    else:
        items.append(("🟢", "형식", "이름·설명 정상", ""))

    # 2 파일
    refs = sorted(set(REF_RE.findall(body)))
    missing = [r for r in refs if not os.path.exists(os.path.join(sdir, r))]
    if missing:
        items.append(("🔴", "파일", "없는 파일: " + ", ".join(missing), "원본에서 빠진 파일 다시 받기 (`툴킷 업데이트해줘`)"))
    elif refs:
        items.append(("🟢", "파일", f"필요한 파일 {len(refs)}개 모두 있음", ""))

    # 3 프로그램
    if meta.get("check"):
        ok, msg = run_check(meta["check"])
        if ok:
            items.append(("🟢", "프로그램", f"설치됨 ({msg})", ""))
        else:
            items.append(("🟡", "프로그램", msg, f"필요할 때 AI가 설치를 물어봄 · {meta.get('needs', meta['check'])}"))

    # 4 제한
    if meta.get("limits"):
        items.append(("🟡", "제한", meta["limits"], "제한이 없는 환경(Claude Code 등)에서 쓰기"))

    # 5 알림 규칙
    if FS_START not in body:
        items.append(("🟡", "알림 규칙", "작동 실패 알림 규칙이 없음", "`툴킷 정리해줘` 로 다시 빌드하면 자동으로 들어감"))

    return name, items


def worst(items):
    return "🔴" if any(i[0] == "🔴" for i in items) else "🟡" if any(i[0] == "🟡" for i in items) else "🟢"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    target = os.path.abspath(sys.argv[1])
    save = "--no-save" not in sys.argv
    if os.path.isfile(os.path.join(target, "SKILL.md")):
        root, dirs = None, [target]
    else:
        root = target
        sroot = os.path.join(root, "skills")
        dirs = [os.path.join(sroot, d) for d in sorted(os.listdir(sroot))
                if os.path.isdir(os.path.join(sroot, d))]

    results = [check_skill(d) for d in dirs]
    today = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    env = f"{platform.system()} · python {platform.python_version()}"
    count = {k: sum(1 for _, it in results if worst(it) == k) for k in ["🟢", "🟡", "🔴"]}

    lines = [
        f"## 🩺 VIT TOOLKIT 점검 결과",
        f"",
        f"- 점검 시각: {today} · 환경: {env}",
        f"- 요약: 🟢 정상 {count['🟢']} · 🟡 주의 {count['🟡']} · 🔴 문제 {count['🔴']}",
        f"",
        "| 상태 | 스킬 | 점검 항목 | 내용 | 해결 방법 |",
        "|---|---|---|---|---|",
    ]
    for name, items in sorted(results, key=lambda r: "🔴🟡🟢".index(worst(r[1]))):
        shown = [i for i in items if i[0] != "🟢"] or [("🟢", "전체", "문제 없음", "")]
        for lvl, what, msg, fix in shown:
            lines.append(f"| {lvl} | `/{name}` | {what} | {msg} | {fix or '-'} |")
    report = "\n".join(lines)
    print(report)

    if save and root:
        rdir = os.path.join(root, "_reports")
        os.makedirs(rdir, exist_ok=True)
        open(os.path.join(rdir, "health.md"), "w", encoding="utf-8").write(report + "\n")
        issues = os.path.join(rdir, "issues.md")
        if not os.path.exists(issues):
            open(issues, "w", encoding="utf-8").write(
                "# 🚨 스킬 작동 문제 기록\n\n스킬이 실제로 작동하지 않았을 때 AI가 한 줄씩 기록합니다.\n\n"
                "| 날짜 | 스킬 | 상태 | 원인 |\n|---|---|---|---|\n")
        print(f"\n💾 저장: _reports/health.md")
    sys.exit(2 if count["🔴"] else 0)


if __name__ == "__main__":
    main()
