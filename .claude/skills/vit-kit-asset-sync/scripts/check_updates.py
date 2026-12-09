#!/usr/bin/env python3
"""
MY-AI-TOOLKIT 원본 업데이트 확인 (vit-kit-asset-sync 전용)

받아 온 스킬(metadata.source 가 있는 것)의 원본이 새로워졌는지 확인하고
_reports/update-status.json 에 결과를 적습니다. 스킬 파일은 바꾸지 않습니다.

사용법:
  python3 check_updates.py <MY-AI-TOOLKIT 폴더>                # 전체 확인
  python3 check_updates.py <MY-AI-TOOLKIT 폴더> vit-dev-mcp-make   # 한 스킬만 확인

확인 방법:
  · 버전이 커밋 7자리 → 깃허브에서 '그 커밋 이후, 그 스킬 경로가 바뀐 커밋'이 있는지
  · metadata.release 가 있으면("주인/저장소") → 깃허브 '최신 릴리스' 이름표(v1.6.1 등)와 숫자로 비교
  · 버전이 0.45.0 같은 숫자 → npm 최신 버전과 비교 (패키지 이름 = metadata.origin, 또는 metadata.npm)
  · metadata.update_check 가 "off" 이면 확인하지 않음 (원본이 너무 자주 바뀌는 경우)
  · 확인 못 하면(인터넷·제한·보관본) update 를 null 로 두고 조용히 넘어감 — 절대 오류로 끝나지 않음
외부 라이브러리 불필요. 깃허브 토큰이 있으면 환경변수 GITHUB_TOKEN 을 씁니다(없어도 됨).
"""
import datetime
import json
import os
import re
import sys
import urllib.parse
import urllib.request

TIMEOUT = 8


def get_json(url):
    headers = {"User-Agent": "vit-toolkit-update-check", "Accept": "application/vnd.github+json"}
    tok = os.environ.get("GITHUB_TOKEN")
    if tok and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {tok}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=TIMEOUT) as r:
        return json.loads(r.read().decode("utf-8"))


def read_meta(path):
    """SKILL.md 머리말의 metadata 값을 간단히 읽는다."""
    text = open(path, encoding="utf-8").read()
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            mm = re.match(r"^\s{2}([a-z-]+):\s*\"?(.*?)\"?\s*$", line)
            if mm:
                meta[mm.group(1)] = mm.group(2)
    return meta


def parse_github(source):
    m = re.search(r"https://github\.com/([^/\s]+)/([^/\s)]+)(?:/(?:tree|blob)/([^/\s)]+)/([^\s)]+))?", source or "")
    if not m:
        return None
    owner, repo, _branch, path = m.groups()
    return owner, repo.removesuffix(".git"), (path or "")


def check_github(source, version):
    gh = parse_github(source)
    if not gh:
        return None, None, "원본 주소를 읽지 못함"
    owner, repo, path = gh
    cur = version[:7]
    base = f"https://api.github.com/repos/{owner}/{repo}"
    since = get_json(f"{base}/commits/{cur}")["commit"]["committer"]["date"]
    q = {"since": since, "per_page": "20"}
    if path:
        q["path"] = path
    newer = []
    for c in get_json(f"{base}/commits?{urllib.parse.urlencode(q)}"):
        if c["sha"].startswith(cur):
            continue
        if c["commit"]["committer"]["date"] <= since:
            continue
        newer.append(c)
    if not newer:
        return False, cur, ""
    top = newer[0]
    msg = top["commit"]["message"].splitlines()[0][:80]
    return True, top["sha"][:7], f"새 변경 {len(newer)}건 — 최근: {msg}"


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def check_npm(pkg, version):
    data = get_json(f"https://registry.npmjs.org/{urllib.parse.quote(pkg, safe='@')}/latest")
    latest = data.get("version", "")
    if not latest:
        return None, None, "npm 최신 버전을 못 읽음"
    return vtuple(latest) > vtuple(version), latest, ""


def check_release(repo, version):
    data = get_json(f"https://api.github.com/repos/{repo}/releases/latest")
    tag = data.get("tag_name", "")
    if not tag:
        return None, None, "최신 릴리스를 못 읽음"
    newer = vtuple(tag) > vtuple(version)
    return newer, tag, (f"새 릴리스 {tag}" if newer else "")


def check_one(meta):
    origin, source, version = meta.get("origin", ""), meta.get("source", ""), meta.get("version", "")
    if origin in ("", "직접 만듦") or not source:
        return None
    res = {"origin": origin, "current": version, "latest": None, "update": None, "note": ""}
    try:
        if meta.get("update_check") == "off":
            res["note"] = "원본이 자주 바뀌어 자동 확인 안 함"
        elif meta.get("release"):
            res["update"], res["latest"], res["note"] = check_release(meta["release"], version)
        elif "보관본" in version:
            res["note"] = "보관된 원본이라 자동 확인 안 함"
        elif re.fullmatch(r"[0-9a-f]{7,40}", version):
            res["update"], res["latest"], res["note"] = check_github(source, version)
        elif re.fullmatch(r"\d+\.\d+\.\d+", version):
            res["update"], res["latest"], res["note"] = check_npm(meta.get("npm", origin), version)
        else:
            res["note"] = "버전 형식을 몰라 확인 안 함"
    except Exception as e:  # 인터넷·제한·주소 오류 등은 조용히 '확인 불가'
        res["update"], res["note"] = None, f"확인 못 함 ({type(e).__name__})"
    return res


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    root = os.path.abspath(sys.argv[1])
    only = set(sys.argv[2:])
    sdir = os.path.join(root, "skills")
    out_path = os.path.join(root, "_reports", "update-status.json")
    try:
        status = json.load(open(out_path, encoding="utf-8"))
    except Exception:
        status = {}
    skills = status.get("skills", {})
    for folder in sorted(os.listdir(sdir)):
        if only and folder not in only:
            continue
        p = os.path.join(sdir, folder, "SKILL.md")
        if not os.path.isfile(p):
            continue
        r = check_one(read_meta(p))
        if r is None:
            skills.pop(folder, None)
            continue
        skills[folder] = r
        mark = {True: "🔔 업데이트 있음", False: "✅ 최신", None: "➖ 확인 불가"}[r["update"]]
        print(f"   {mark}  {folder}  (지금 {r['current']} → 원본 {r['latest'] or '?'}) {r['note']}")
    status = {"checked_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "skills": skills}
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    json.dump(status, open(out_path, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    open(out_path, "a", encoding="utf-8").write("\n")
    print(f"📝 결과 저장 → _reports/update-status.json")


if __name__ == "__main__":
    main()
