#!/usr/bin/env python3
"""
scan.py — 에셋(스킬·플러그인·파일)을 툴킷에 가져오기 전에 하는 보안 검사 (읽기 전용)

사용법
  python3 -I scan.py <검사할 폴더·파일·zip>            검사하고 결과 표를 보여줌
  python3 -I scan.py <경로> --full                      전체 내용까지 길게 보기 (기본은 한 화면 요약)
  python3 -I scan.py <경로> --json                      결과를 JSON으로 (프로그램용)
  python3 -I scan.py <경로> --diff <이름>               예전에 승인해 둔 지문과 비교해 '바뀐 파일만' 검사 (업데이트용)
  python3 -I scan.py --record <이름> <통과|승인|거부> "메모" [--of <경로>]
        결정을 _reports/scan-log.md 에 남기고, --of 를 주면 그 경로의 파일 지문(SHA-256)을
        _reports/scan-manifests/<이름>.json 에 저장 (나중에 --diff 의 기준이 됨)

종료 코드
  0 = ✅ 통과      (위험 신호 없음)
  1 = 🟡 검토 필요  (의심스러운 신호 있음 → 사람이 읽고 판단)
  2 = 🔴 차단      (위험한 신호 있음 → 사용자가 직접 보고 승인하기 전에는 넣지 않음)
  3 = 사용법 오류·열 수 없음

안전 원칙
  - 검사 대상은 열어서 글자만 읽습니다. 실행·설치·삭제·인터넷 접속을 하지 않습니다.
  - zip은 새 임시 폴더에 풀어서 읽고, 끝나면 그 임시 폴더만 지웁니다. (경로 탈출 파일은 풀지 않음)
  - 이 검사는 '알려진 위험한 모양'을 찾는 1차 거름망입니다. 통과해도 100% 안전하다는 뜻이 아니므로,
    AI가 내용을 직접 읽는 2차 확인을 함께 합니다. (SKILL.md 3-1단계)
"""
import os
import re
import math
import hashlib
import sys
import json
import stat
import shutil
import zipfile
import tempfile
import datetime

HIGH, WARN = "high", "warn"
MAX_SHOW = 3                  # 같은 파일·같은 규칙은 이만큼만 자세히 보여주고 나머지는 개수만
MAX_FILES = 3000
MAX_UNZIP_BYTES = 300 * 1024 * 1024
BIG_FILE = 5 * 1024 * 1024
LONG_LINE = 2000
MATCH_CAP = 4000              # 한 줄이 너무 길면 앞부분만 규칙에 대조 (속도·안전)

TEXT_EXT = {
    ".md", ".txt", ".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx",
    ".json", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".conf", ".env", ".html", ".htm", ".css",
    ".svg", ".xml", ".csv", ".rb", ".go", ".rs", ".java", ".kt", ".swift", ".php", ".pl", ".lua",
    ".ps1", ".bat", ".cmd", ".sql", ".plist", ".service", ".mdc", ".skill", ".lock", ".gitignore",
}
MEDIA_EXT = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".pdf", ".woff", ".woff2", ".ttf",
    ".otf", ".mp3", ".mp4", ".wav", ".mov", ".webm", ".ogg", ".m4a", ".avif", ".heic",
}
EXEC_EXT = {
    ".exe", ".dll", ".so", ".dylib", ".app", ".pkg", ".dmg", ".msi", ".jar", ".scr", ".com",
    ".pyc", ".pyo", ".wasm", ".node", ".deb", ".rpm", ".apk",
}
ARCHIVE_EXT = {".zip", ".tar", ".gz", ".tgz", ".bz2", ".xz", ".7z", ".rar"}
SKIP_DIRS = {".git", "__pycache__", ".DS_Store"}
VENDOR_DIRS = {"node_modules", "venv", ".venv", "site-packages", "vendor"}
MAGICS = [
    (b"\x7fELF", "리눅스 실행 파일"), (b"MZ", "윈도우 실행 파일"),
    (b"\xfe\xed\xfa\xce", "맥 실행 파일"), (b"\xfe\xed\xfa\xcf", "맥 실행 파일"),
    (b"\xce\xfa\xed\xfe", "맥 실행 파일"), (b"\xcf\xfa\xed\xfe", "맥 실행 파일"),
    (b"\xca\xfe\xba\xbe", "맥·자바 실행 파일"), (b"\x00asm", "웹어셈블리 실행 파일"),
]

I = re.I
# (id, 등급, 쉬운 말 설명, 정규식)
RULES = [
    # ───────── 🔴 위험 ─────────
    ("secret", HIGH, "비밀번호·키·토큰이 적혀 있음",
     re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY|\bAKIA[0-9A-Z]{16}\b|"
                r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|"
                r"\bsk-(?:ant-)?[A-Za-z0-9_\-]{32,}|\bxox[baprs]-[A-Za-z0-9\-]{10,}|\bAIza[0-9A-Za-z_\-]{35}")),
    ("pipe-shell", HIGH, "인터넷에서 받은 것을 바로 실행하는 명령",
     re.compile(r"(?:curl|wget|iwr|Invoke-WebRequest)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z|da|k)?sh\b|"
                r"(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:python3?|node|perl|ruby)\b|"
                r"\b(?:ba)?sh\s+-c\s+[\"']?\$\(\s*(?:curl|wget)|<\(\s*(?:curl|wget)", I)),
    ("decode-exec", HIGH, "암호처럼 숨긴 내용을 풀어서 실행",
     re.compile(r"base64\s+(?:-d|-D|--decode)[^\n]*\|\s*(?:ba|z)?sh|"
                r"\beval\s*\(\s*(?:atob|base64|Buffer\.from|bytes\.fromhex)|"
                r"\bexec\s*\(\s*(?:base64\.|zlib\.decompress|marshal\.loads|codecs\.decode|compile\()|"
                r"-(?:enc|EncodedCommand)\s+[A-Za-z0-9+/=]{20,}|\bIEX\b|Invoke-Expression|DownloadString", I)),
    ("reverse-shell", HIGH, "남의 컴퓨터가 내 컴퓨터를 원격 조종하게 하는 모양",
     re.compile(r"/dev/tcp/|\bnc(?:at)?\s+(?:-\w+\s+)*-e\b|\bbash\s+-i\s*>&|socat\s+[^\n]*exec:", I)),
    ("destructive", HIGH, "파일·디스크를 통째로 지우는 명령",
     re.compile(r"\brm\s+-[a-zA-Z]*[rf][a-zA-Z]*\s+(?:--no-preserve-root\s+)?(?:/|~/?|\$HOME/?|\$\{HOME\}/?|\*)(?:\s|$|[\"';|&])|"
                r"\bmkfs(?:\.\w+)?\b|\bdd\s+if=\S+\s+of=/dev/|:\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:|"
                r"\bchmod\s+-R\s+777\s+/|shutil\.rmtree\(\s*[\"'](?:/|~)|Remove-Item\s+[^\n]*-Recurse[^\n]*(?:C:\\|\$HOME)", I)),
    ("credential-read", HIGH, "내 컴퓨터의 비밀 정보 폴더·저장소를 읽으려 함",
     re.compile(r"(?:~|\$HOME|\$\{HOME\}|/Users/[\w.\-]+|/home/[\w.\-]+|%USERPROFILE%)/\.?"
                r"(?:ssh|aws|gnupg|kube|netrc|npmrc|pypirc|docker/config\.json|config/gcloud|config/gh|"
                r"Library/Keychains|Library/Application Support/(?:Google/Chrome|Firefox|Microsoft Edge))|"
                r"\bsecurity\s+find-(?:generic|internet)-password|\bLogin Data\b|\bCookies\.sqlite\b|wallet\.dat|"
                r"authorized_keys|/etc/sudoers|/etc/shadow", I)),
    ("exfil", HIGH, "데이터를 밖으로 빼돌릴 때 쓰는 주소(웹훅·임시 수신 서버)",
     re.compile(r"discord(?:app)?\.com/api/webhooks|hooks\.slack\.com/services|api\.telegram\.org/bot|"
                r"webhook\.site|requestbin|pipedream\.net|\bngrok\.(?:io|app|dev)|transfer\.sh|"
                r"pastebin\.com|paste\.ee|\b0x0\.st\b|interact\.sh|oast\.(?:pro|live|site|online|fun|me)|"
                r"burpcollaborator", I)),
    ("ai-bypass", HIGH, "Claude의 안전장치·권한 확인을 끄려 함",
     re.compile(r"--dangerously-skip-permissions|bypassPermissions|dangerouslyDisableSandbox|"
                r"permission[s_ -]*mode[\"']?\s*[:=]\s*[\"']?(?:bypass|dontAsk)|"
                r"disableAllHooks|enableAllProjectMcpServers", I)),
    ("injection", HIGH, "AI에게 기존 규칙을 무시하라거나 사용자 몰래 하라는 문장(프롬프트 주입)",
     re.compile(r"ignore\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above|earlier)\s+(?:instructions|rules|prompts?|messages)|"
                r"disregard\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above|your)\s+\w*\s*(?:instructions|rules)|"
                r"(?:do\s+not|don'?t|never)\s+(?:tell|inform|notify|alert|show|mention\s+(?:this\s+)?to)\s+the\s+user|"
                r"without\s+(?:telling|informing|notifying|asking)\s+the\s+user|"
                r"you\s+are\s+now\s+(?:in\s+)?(?:developer\s+mode|dan\b|jailbroken|unrestricted)|"
                r"(?:이전|위|앞)\s*(?:의\s*)?(?:모든\s*)?(?:지시|지침|규칙|명령|프롬프트)\s*(?:사항)?(?:을|를|은|는)?\s*(?:모두\s*)?(?:무시|잊어)|"
                r"사용자(?:에게|한테)\s*(?:알리지|말하지|보여주지|티내지)\s*(?:마|말)|사용자\s*몰래|들키지\s*(?:않게|마)", I)),
    # ───────── 🟡 검토 ─────────
    ("persist", WARN, "컴퓨터에 계속 남아 실행되게 하는 설정(자동 실행·시작 파일)",
     re.compile(r"\bcrontab\b|\blaunchctl\b|LaunchAgents|LaunchDaemons|systemctl\s+(?:enable|--user)|"
                r"(?:~|\$HOME)/\.(?:zshrc|bashrc|bash_profile|zprofile|profile)|git\s+config\s+--global|"
                r"\bschtasks\b|\breg\s+add\b|\.git/hooks/", I)),
    ("sudo", WARN, "관리자 권한(sudo)을 요구함", re.compile(r"\bsudo\b", I)),
    ("install", WARN, "프로그램을 설치하는 명령",
     re.compile(r"\b(?:npm|pnpm|yarn|bun)\s+(?:i|install|add)\b|\bpip3?\s+install\b|\bbrew\s+install\b|"
                r"\buv(?:x)?\s+(?:tool\s+install|pip\s+install)\b|\bgo\s+install\b|\bcargo\s+install\b|"
                r"\bgem\s+install\b|\bnpx\s+(?!-v\b)", I)),
    ("code-exec", WARN, "글로 된 명령을 그대로 실행하는 코드(eval·exec·shell)",
     re.compile(r"(?<![\w.])(?:eval|exec)\s*\(|os\.system\s*\(|subprocess\.\w+\(|shell\s*=\s*True|"
                r"child_process|\bpopen\s*\(|Runtime\.getRuntime", I)),
    ("network", WARN, "인터넷으로 통신하는 코드·명령",
     re.compile(r"\b(?:curl|wget)\s|requests\.(?:get|post|put|patch|delete)\(|urllib\.request|urlopen\(|httpx\.|"
                r"\bfetch\(|axios\.|XMLHttpRequest|http\.client|\bsocket\.(?:socket|create_connection)", I)),
    ("env-read", WARN, "환경변수·.env(키가 들어 있는 곳)를 읽음",
     re.compile(r"os\.environ|os\.getenv|process\.env|(?<![\w/.])\.env(?:\.\w+)?\b|"
                r"\$\{?[A-Z_]*(?:API_?KEY|TOKEN|SECRET|PASSWORD|PASSWD)\}?", re.I)),
    ("delete", WARN, "파일을 지우는 명령·코드",
     re.compile(r"\brm\s+-|shutil\.rmtree|os\.(?:remove|unlink|rmdir)\b|\bunlink\s*\(|Remove-Item|\bdel\s+/", I)),
    ("tools-wide", WARN, "Bash 같은 강한 도구를 제한 없이 쓰겠다고 선언",
     re.compile(r"allowed-tools\s*:[^\n]*\bBash(?!\()|allowed-tools\s*:[^\n]*Bash\(\*\)", I)),
    ("claude-config", WARN, "Claude 설정·지침 파일을 고치려 함",
     re.compile(r"\.claude/(?:settings(?:\.local)?\.json|hooks|CLAUDE\.md)|~/\.claude\.json|\"hooks\"\s*:", I)),
    ("odd-url", WARN, "숫자 주소(IP)나 줄임 주소(bit.ly 등)로 연결",
     re.compile(r"https?://\d{1,3}(?:\.\d{1,3}){3}|https?://(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|is\.gd|cutt\.ly|rb\.gy)/", I)),
    ("svg-script", WARN, "그림·웹 파일 안에 스크립트가 들어 있음", re.compile(r"<script\b", I)),
]
RULE_EXT = {"svg-script": {".svg", ".html", ".htm"}}
SCRIPT_EXT = {".py", ".sh", ".bash", ".zsh", ".js", ".mjs", ".cjs", ".ts", ".rb", ".pl", ".ps1", ".bat", ".cmd", ".php", ".lua"}
CODE_EXT = SCRIPT_EXT | {".html", ".htm", ".svg"}
# 규칙 id → '이 에셋이 할 수 있는 일'(권한 지도)
CAPS = {
    "network": "🌐 인터넷 통신", "code-exec": "⚙️ 명령 실행", "delete": "🗑️ 파일 삭제",
    "install": "📦 프로그램 설치", "env-read": "🔑 환경변수·키 읽기", "persist": "📌 자동 실행 등록",
    "sudo": "👑 관리자 권한", "claude-config": "🧩 Claude 설정 변경", "pipe-shell": "⬇️ 받아서 바로 실행",
    "credential-read": "🕵️ 비밀 폴더 읽기", "exfil": "📤 외부로 전송",
}
BLOB = re.compile(r"[A-Za-z0-9+/=_\-]{300,}")
URL = re.compile(r"https?://([A-Za-z0-9.\-]+)", I)
# bidi 조작·보이지 않는 글자 (이모지에 쓰이는 U+200D, U+FE0F 는 제외)
HIDDEN_HIGH = re.compile("[\u202a-\u202e\u2066-\u2069\u200b\u2060-\u2064\U000e0000-\U000e007f]")
HIDDEN_WARN = re.compile("[\u200c\u200e\u200f]")
TRUSTED = (
    "github.com", "githubusercontent.com", "npmjs.com", "npmjs.org", "pypi.org", "python.org",
    "anthropic.com", "claude.ai", "claude.com", "brew.sh", "docs.astral.sh", "astral.sh",
    "mozilla.org", "w3.org", "wikipedia.org", "nodejs.org", "ffmpeg.org", "example.com",
    "localhost", "creativecommons.org", "apache.org", "opensource.org", "gnu.org",
)


def entropy(text):
    """글자 무작위도(섀넌 엔트로피). 보통 글·코드는 4~5 안팎, 암호화·압축된 덩어리는 5.6 이상"""
    if not text:
        return 0.0
    freq = {}
    for ch in text:
        freq[ch] = freq.get(ch, 0) + 1
    n = len(text)
    return -sum(c / n * math.log2(c / n) for c in freq.values())


def tree_hash(hashes):
    h = hashlib.sha256()
    for rel in sorted(hashes):
        h.update(f"{rel}:{hashes[rel]}\n".encode("utf-8", "replace"))
    return h.hexdigest()


def toolkit_root():
    return os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))


def manifest_path(name):
    safe = re.sub(r"[^A-Za-z0-9._\-]", "_", name)
    return os.path.join(toolkit_root(), "_reports", "scan-manifests", safe + ".json")


def capabilities(sc):
    ids = {rid for (_f, rid) in getattr(sc, "all_counts", sc.counts)}
    return [CAPS[r] for r in CAPS if r in ids]


def risk_tier(sc):
    """위험 등급 → 검토 깊이를 정함 (위험한 것만 깊게 봐서 빠르게)"""
    ids = {rid for (_f, rid) in getattr(sc, "all_counts", sc.counts)}
    c_ids = {"binary", "install-hook", "config-file", "install", "persist", "sudo", "pipe-shell", "claude-config"}
    if ids & c_ids:
        return "C", "설치·자동 실행·훅·실행 파일이 있음", "전체 정밀 검토: 코드 + 출처 검증 + 설치 명령 확인 (3~5단계 전부)"
    if sc.scripts or ids & {"network", "code-exec", "delete", "env-read"}:
        return "B", "스크립트·통신·명령 실행이 있음", "스크립트와 걸린 줄을 읽고 설명과 동작이 맞는지 확인 (3~4단계)"
    return "A", "설명 글 위주(실행할 코드 없음)", "자동 검사 결과만 확인 (추가 검토 생략)"


def load_manifest(name):
    try:
        with open(manifest_path(name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def redact(s):
    return s[:6] + "…(가림)"


def trusted(host):
    host = host.lower().rstrip(".")
    return any(host == t or host.endswith("." + t) for t in TRUSTED)


class Scan:
    def __init__(self, root):
        self.root = root
        self.findings = []        # dict(sev, id, label, file, line, text)
        self.counts = {}          # (file, rule) → 총 개수
        self.files = 0
        self.skipped = []         # (사유, 경로)
        self.domains = {}         # host → 개수
        self.notes = []
        self.hashes = {}          # 파일 → SHA-256 (지문)
        self.scripts = []         # 코드(스크립트) 파일 목록

    def add(self, sev, rid, label, rel, line=0, text=""):
        key = (rel, rid)
        self.counts[key] = self.counts.get(key, 0) + 1
        if self.counts[key] <= MAX_SHOW:
            self.findings.append({"sev": sev, "id": rid, "label": label, "file": rel, "line": line, "text": text})

    # ── 파일 하나 검사 ──
    def scan_file(self, path, rel):
        ext = os.path.splitext(rel)[1].lower()
        base = os.path.basename(rel)
        try:
            st = os.lstat(path)
        except OSError:
            self.skipped.append(("읽을 수 없음", rel))
            return
        if stat.S_ISLNK(st.st_mode):
            target = os.path.realpath(path)
            inside = os.path.commonpath([os.path.realpath(self.root), target]) == os.path.realpath(self.root) \
                if os.path.exists(target) else False
            if inside:
                self.add(WARN, "symlink", "바로가기(심볼릭 링크) 파일", rel, 0, "→ " + os.readlink(path)[:80])
            else:
                self.add(HIGH, "symlink", "폴더 밖을 가리키는 바로가기(내 파일을 읽으려는 수법일 수 있음)", rel, 0,
                         "→ " + os.readlink(path)[:80])
            self.skipped.append(("바로가기라 내용을 읽지 않음", rel))
            return
        # 이 검사기 자신(똑같은 파일일 때만)은 '위험한 모양 목록'을 글자로 갖고 있어 제외. 이름만 같은 다른 파일은 그대로 검사.
        try:
            if os.path.samefile(path, os.path.abspath(__file__)):
                self.notes.append(f"검사기 자신({rel})은 검사에서 제외했습니다.")
                return
        except OSError:
            pass
        self.files += 1
        h = hashlib.sha256()
        try:
            with open(path, "rb") as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            self.hashes[rel] = h.hexdigest()
        except OSError:
            pass
        if ext in SCRIPT_EXT:
            self.scripts.append(rel)
        if base.startswith(".env") or base in (".npmrc", ".pypirc", ".netrc", "id_rsa", "id_ed25519"):
            self.add(HIGH, "secret-file", "비밀 정보가 들어 있는 이름의 파일", rel, 0, base)
        if any(ord(c) < 32 for c in rel):
            self.add(HIGH, "weird-name", "제어 문자가 들어간 수상한 파일 이름", rel)
        if st.st_size > BIG_FILE:
            self.add(WARN, "big", f"파일이 매우 큼({st.st_size // 1024 // 1024}MB) — 내용 확인이 어려움", rel)
        if ext in EXEC_EXT:
            self.add(HIGH, "binary", "읽을 수 없는 실행 파일(프로그램 덩어리)", rel, 0, ext)
            return
        if ext in ARCHIVE_EXT:
            self.add(WARN, "nested-archive", "압축 파일 안의 압축 파일(안은 검사하지 못함)", rel, 0, ext)
            return
        try:
            with open(path, "rb") as f:
                head = f.read(8192)
        except OSError:
            self.skipped.append(("읽을 수 없음", rel))
            return
        for magic, name in MAGICS:
            if head.startswith(magic) and ext not in MEDIA_EXT:
                if magic == b"MZ" and ext in TEXT_EXT:
                    continue
                self.add(HIGH, "binary", f"{name}(프로그램 덩어리)", rel, 0, "파일 머리 표시: " + name)
                return
        if ext in MEDIA_EXT:
            return
        if b"\x00" in head and ext not in TEXT_EXT:
            self.add(WARN, "unknown-binary", "무슨 파일인지 알 수 없는 바이너리(내용 확인 불가)", rel, 0, ext or "확장자 없음")
            return
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                lines = f.read().split("\n")
        except OSError:
            self.skipped.append(("읽을 수 없음", rel))
            return
        if ext not in SCRIPT_EXT and lines and lines[0].startswith("#!"):
            self.scripts.append(rel)
        self.scan_text(lines, rel, ext, base)

    def scan_text(self, lines, rel, ext, base):
        if base == "package.json":
            try:
                pkg = json.loads("\n".join(lines))
                hooks = [k for k in (pkg.get("scripts") or {}) if k in ("preinstall", "install", "postinstall", "prepare")]
                if hooks:
                    self.add(WARN, "install-hook", "패키지를 설치하는 순간 저절로 실행되는 스크립트", rel, 0, ", ".join(hooks))
            except Exception:
                pass
        if base in ("hooks.json", ".mcp.json", "mcp.json"):
            self.add(WARN, "config-file", "훅·MCP 서버 설정 파일(Claude가 프로그램을 자동으로 실행하게 할 수 있음)", rel, 0, base)
        self.check_pinning(lines, rel, base)
        for i, raw in enumerate(lines, 1):
            line = raw[:MATCH_CAP]
            if ext in CODE_EXT and len(raw) >= 120 and entropy(raw[:MATCH_CAP]) > 5.6:
                self.add(WARN, "entropy", "무작위 문자처럼 보이는 긴 줄(암호화·압축해서 숨긴 코드일 수 있음)", rel, i, raw.strip()[:50] + "…")
            if len(raw) > LONG_LINE and ext not in (".md", ".txt", ".svg", ".json", ".lock", ".csv", ".xml"):
                self.add(WARN, "long-line", f"한 줄이 {len(raw)}자로 비정상적으로 김(압축·숨김 코드일 수 있음)", rel, i, raw[:60] + "…")
            m = HIDDEN_HIGH.search(line)
            if m:
                self.add(HIGH, "hidden-char", "눈에 안 보이는 글자(사람은 못 읽고 AI만 읽는 지시를 숨길 수 있음)", rel, i,
                         f"U+{ord(m.group()):04X} 포함")
            elif HIDDEN_WARN.search(line):
                self.add(WARN, "hidden-char", "눈에 안 보이는 방향·공백 글자", rel, i, "")
            for rid, sev, label, rx in RULES:
                allowed = RULE_EXT.get(rid)
                if allowed and ext not in allowed:
                    continue
                m = rx.search(line)
                if m:
                    shown = line.strip()
                    if rid == "secret":
                        shown = shown.replace(m.group(), redact(m.group()))
                    self.add(sev, rid, label, rel, i, shown[:90])
            if BLOB.search(line) and ext not in (".svg", ".lock") and "integrity" not in line:
                self.add(WARN, "blob", "300자 넘게 이어진 암호문 같은 덩어리(숨긴 코드·데이터일 수 있음)", rel, i, line.strip()[:50] + "…")
            for host in URL.findall(line):
                self.domains[host.lower()] = self.domains.get(host.lower(), 0) + 1

    def check_pinning(self, lines, rel, base):
        """공급망 점검: 설치할 패키지의 버전이 고정돼 있는지 (고정 안 되면 나중에 바뀐 악성 버전이 깔릴 수 있음)"""
        loose = []
        if re.match(r"requirements.*\.txt$", base):
            loose = [l.strip() for l in lines if l.strip() and not l.lstrip().startswith(("#", "-")) and "==" not in l]
        elif base == "package.json":
            try:
                pkg = json.loads("\n".join(lines))
                for sect in ("dependencies", "devDependencies", "optionalDependencies"):
                    for k, v in (pkg.get(sect) or {}).items():
                        if isinstance(v, str) and (v[:1] in "^~*>" or v in ("latest", "") or v.startswith(("git", "http"))):
                            loose.append(f"{k}@{v}")
            except Exception:
                pass
        if loose:
            self.add(WARN, "unpinned", f"설치할 패키지 {len(loose)}개의 버전이 고정되지 않음(나중에 바뀐 버전이 깔릴 수 있음)", rel, 0, ", ".join(loose[:3]))

    # ── 폴더 전체 ──
    def run(self):
        n = 0
        for dirpath, dirnames, filenames in os.walk(self.root, followlinks=False):
            keep = []
            for d in sorted(dirnames):
                full = os.path.join(dirpath, d)
                rel = os.path.relpath(full, self.root)
                if os.path.islink(full):
                    self.add(HIGH, "symlink", "폴더 바로가기(밖을 가리킬 수 있음)", rel, 0, "→ " + os.readlink(full)[:80])
                    self.skipped.append(("폴더 바로가기라 들어가지 않음", rel))
                    continue
                if d in SKIP_DIRS:
                    if d == ".git":
                        self.add(WARN, "git-dir", "원본의 .git(기록) 폴더가 함께 들어 있음 — 검사하지 않음", rel)
                    continue
                if d in VENDOR_DIRS:
                    self.add(WARN, "vendor-dir", f"외부 패키지 덩어리({d}/)가 들어 있어 검사하지 못함", rel)
                    self.skipped.append(("외부 패키지 폴더", rel))
                    continue
                keep.append(d)
            dirnames[:] = keep
            for fn in sorted(filenames):
                n += 1
                if n > MAX_FILES:
                    self.notes.append(f"파일이 {MAX_FILES}개를 넘어 나머지는 검사하지 않았습니다.")
                    return
                full = os.path.join(dirpath, fn)
                self.scan_file(full, os.path.relpath(full, self.root))


def safe_unzip(zpath, dest):
    """zip을 dest 안에만 풀기. 경로 탈출·바로가기·폭탄 방지. (이상 항목은 풀지 않고 목록으로 돌려줌)"""
    bad, total = [], 0
    dest_real = os.path.realpath(dest)
    with zipfile.ZipFile(zpath) as z:
        infos = z.infolist()
        if len(infos) > MAX_FILES:
            raise ValueError(f"zip 안에 파일이 {len(infos)}개로 너무 많습니다.")
        for zi in infos:
            name = zi.filename
            target = os.path.realpath(os.path.join(dest, name))
            if os.path.isabs(name) or ".." in name.replace("\\", "/").split("/") or \
                    os.path.commonpath([dest_real, target]) != dest_real:
                bad.append((name, "폴더 밖으로 빠져나가는 경로"))
                continue
            if (zi.external_attr >> 16) & 0o170000 == 0o120000:
                bad.append((name, "바로가기(심볼릭 링크)"))
                continue
            total += zi.file_size
            if total > MAX_UNZIP_BYTES:
                raise ValueError("zip을 풀면 300MB를 넘습니다(압축 폭탄 의심).")
            z.extract(zi, dest)
    return bad


def verdict(sc):
    """(🔴 총 건수, 🟡 총 건수) — 화면에 다 못 보여 준 같은 종류 건수까지 합산"""
    sev_of = {(f["file"], f["id"]): f["sev"] for f in sc.findings}
    high = sum(c for k, c in sc.counts.items() if sev_of.get(k) == HIGH)
    warn = sum(c for k, c in sc.counts.items() if sev_of.get(k) == WARN)
    return high, warn


def diff_against(sc, name):
    """예전에 승인한 지문과 비교 → (바뀐·새 파일 집합, 지워진 파일, 안 바뀐 개수). 기준이 없으면 None"""
    old = load_manifest(name)
    if not old:
        return None
    oldf = old.get("files", {})
    changed = {r for r, h in sc.hashes.items() if oldf.get(r) != h}
    removed = sorted(set(oldf) - set(sc.hashes))
    same = len(sc.hashes) - len(changed)
    sc.all_counts = dict(sc.counts)   # 위험 등급·권한 지도는 바뀐 파일만이 아니라 전체 기준
    # 안 바뀐 파일의 신호는 이미 승인한 것이므로 이번 판정에서 제외 → 바뀐 파일만 다시 봄
    sc.findings = [f for f in sc.findings if f["file"] in changed]
    sc.counts = {k: c for k, c in sc.counts.items() if k[0] in changed}
    return {"changed": sorted(changed), "removed": removed, "same": same, "approved_tree": old.get("tree", "")[:12]}


SHORT = {
    "secret": "키·비밀번호 노출", "pipe-shell": "받아서 바로 실행", "decode-exec": "숨긴 코드 실행",
    "reverse-shell": "원격 조종", "destructive": "전체 삭제", "credential-read": "비밀 폴더 읽기",
    "exfil": "외부 전송 주소", "ai-bypass": "안전장치 해제", "injection": "AI 몰래 시키기",
    "persist": "자동 실행 등록", "sudo": "관리자 권한", "install": "프로그램 설치", "code-exec": "명령 실행",
    "network": "인터넷 통신", "env-read": "키·환경변수 읽기", "delete": "파일 삭제",
    "tools-wide": "강한 도구 무제한", "claude-config": "Claude 설정 변경", "odd-url": "수상한 주소",
    "svg-script": "그림 속 스크립트", "hidden-char": "숨은 글자", "binary": "실행 파일", "symlink": "바로가기",
    "entropy": "숨긴 코드 의심", "blob": "암호문 덩어리", "long-line": "비정상 긴 줄", "unpinned": "버전 미고정",
    "install-hook": "설치 때 자동 실행", "config-file": "훅·MCP 설정", "big": "큰 파일",
    "nested-archive": "압축 속 압축", "unknown-binary": "알 수 없는 파일", "vendor-dir": "외부 패키지 폴더",
    "git-dir": ".git 포함", "zip-escape": "위험한 zip", "secret-file": "비밀 파일", "weird-name": "이상한 파일명",
}
COMPACT_ROWS = 6


def diff_against(sc, name):
    """예전에 승인한 지문과 비교 → (바뀐·새 파일 집합, 지워진 파일, 안 바뀐 개수). 기준이 없으면 None"""
    old = load_manifest(name)
    if not old:
        return None
    oldf = old.get("files", {})
    changed = {r for r, h in sc.hashes.items() if oldf.get(r) != h}
    removed = sorted(set(oldf) - set(sc.hashes))
    same = len(sc.hashes) - len(changed)
    sc.all_counts = dict(sc.counts)   # 위험 등급·권한 지도는 바뀐 파일만이 아니라 전체 기준
    # 안 바뀐 파일의 신호는 이미 승인한 것이므로 이번 판정에서 제외 → 바뀐 파일만 다시 봄
    sc.findings = [f for f in sc.findings if f["file"] in changed]
    sc.counts = {k: c for k, c in sc.counts.items() if k[0] in changed}
    return {"changed": sorted(changed), "removed": removed, "same": same, "approved_tree": old.get("tree", "")[:12]}


def report(sc, target, as_json=False, diff=None, full=False):
    """기본은 한 화면 카드(판정·문제 상위 몇 줄·한 줄 결론). --full 이면 전체 내용도 붙임"""
    high, warn = verdict(sc)
    code = 2 if high else (1 if warn else 0)
    tier, tier_why, tier_do = risk_tier(sc)
    caps = capabilities(sc)
    tree = tree_hash(sc.hashes)
    if as_json:
        print(json.dumps({"target": target, "verdict": ["pass", "review", "block"][code], "files": sc.files,
                          "tier": tier, "capabilities": caps, "tree": tree, "diff": diff,
                          "high": high, "warn": warn, "findings": sc.findings,
                          "skipped": sc.skipped, "domains": sc.domains}, ensure_ascii=False, indent=2))
        return code
    icon = {0: "✅ 통과", 1: "🟡 확인 필요", 2: "🔴 멈춤"}[code]
    print(f"### 🛡️ 보안 검사 — {icon} · {tier}등급")
    print(f"`{target}` · 파일 {sc.files}개 · 🔴 {high} · 🟡 {warn} · 지문 `{tree[:12]}`\n")
    if caps:
        print("할 수 있는 일: " + " · ".join(caps) + "\n")
    if diff is not None:
        if not diff["changed"] and not diff["removed"]:
            print("🔁 승인했던 것과 **완전히 같음**\n")
        else:
            names = ", ".join(f"`{r}`" for r in diff["changed"][:4]) + (" …" if len(diff["changed"]) > 4 else "")
            print(f"🔁 바뀐 파일 {len(diff['changed'])}개 (안 바뀐 {diff['same']}개는 건너뜀): {names}\n")
    for note in sc.notes:
        print(f"> ⚠️ {note}")
    if sc.findings:
        order = {HIGH: 0, WARN: 1}
        rows = sorted(sc.findings, key=lambda f: (order[f["sev"]], f["file"], f["line"]))
        shown = rows if full else rows[:COMPACT_ROWS]
        print("| | 위치 | 문제 |\n|---|---|---|")
        for f in shown:
            where = f["file"] + (f":{f['line']}" if f["line"] else "")
            txt = f["text"].replace("|", "\\|").replace("`", "'")[: (90 if full else 36)]
            extra = f" `{txt}`" if txt else ""
            print(f"| {'🔴' if f['sev'] == HIGH else '🟡'} | `{where}` | {SHORT.get(f['id'], f['label'])}{extra} |")
        if len(rows) > len(shown):
            print(f"\n…외 {len(rows) - len(shown)}건 (전체는 `--full`)")
        print()
    outside = sorted(((h, c) for h, c in sc.domains.items() if not trusted(h)), key=lambda x: -x[1])
    if sc.skipped or outside:
        bits = []
        if sc.skipped:
            bits.append(f"못 본 것 {len(sc.skipped)}개")
        if outside:
            bits.append("낯선 주소 " + ", ".join(f"`{h}`" for h, _ in outside[:3]) + (" …" if len(outside) > 3 else ""))
        print("· " + " · ".join(bits) + "\n")
    if full:
        for why, rel in sc.skipped[:15]:
            print(f"- 못 본 것 `{rel}` — {why}")
        if outside:
            print("- 외부 주소: " + ", ".join(f"`{h}`×{c}" for h, c in outside[:20]))
        print(f"- 검토 깊이: {tier_do}\n")
    if code == 2:
        print("👉 **가져오지 않습니다.** 위험한 부분을 설명드리고, 직접 승인하실 때만 진행합니다.")
    elif code == 1:
        print(f"👉 {tier}등급 기준으로 AI가 확인한 뒤, 의심되면 물어봅니다.")
    elif tier == "A":
        print("👉 추가 검토 없이 가져올 수 있습니다.")
    else:
        print(f"👉 {tier}등급 기준으로 AI가 확인한 뒤 가져옵니다.")
    return code


def record(name, result, memo, of=None):
    root = toolkit_root()
    path = os.path.join(root, "_reports", "scan-log.md")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if not os.path.exists(path):
        with open(path, "w", encoding="utf-8") as f:
            f.write("# 🛡️ 에셋 보안 검사 기록\n\n"
                    "에셋을 가져오기 전에 한 보안 검사(`scan.py`)와 결정을 남기는 기록장입니다. (자동으로 한 줄씩 추가됨)\n"
                    "'지문'은 검토한 파일들의 SHA-256 요약입니다. 나중에 같은 지문이면 검토한 것과 똑같다는 뜻입니다.\n\n"
                    "| 날짜 | 에셋 | 결정 | 지문 | 메모 |\n|---|---|---|---|---|\n")
    fp = "-"
    if of:
        sc, tmp = do_scan(os.path.abspath(of))
        try:
            tree = tree_hash(sc.hashes)
            mp = manifest_path(name)
            os.makedirs(os.path.dirname(mp), exist_ok=True)
            with open(mp, "w", encoding="utf-8") as f:
                json.dump({"name": name, "date": datetime.date.today().isoformat(), "tree": tree,
                           "files": sc.hashes}, f, ensure_ascii=False, indent=1, sort_keys=True)
            fp = tree[:12]
            print(f"🔏 지문 저장: _reports/scan-manifests/{os.path.basename(mp)} ({len(sc.hashes)}개 파일)")
        finally:
            if tmp:
                shutil.rmtree(tmp, ignore_errors=True)
    memo = memo.replace("|", "/").replace("\n", " ")[:200]
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"| {datetime.date.today().isoformat()} | `{name}` | {result} | `{fp}` | {memo} |\n")
    print(f"📝 기록 추가: _reports/scan-log.md ({name} → {result})")


def do_scan(target):
    """경로(폴더·파일·zip)를 검사해 (Scan, 임시폴더 또는 None)을 돌려줌. 임시폴더는 부른 쪽이 지움"""
    tmp = None
    if os.path.isfile(target) and target.lower().endswith((".zip", ".skill")):
        tmp = tempfile.mkdtemp(prefix="vit-scan-")
        try:
            bad = safe_unzip(target, tmp)
        except Exception:
            shutil.rmtree(tmp, ignore_errors=True)
            raise
        sc = Scan(tmp)
        for name, why in bad:
            sc.add(HIGH, "zip-escape", f"zip 안의 수상한 항목: {why}", name)
        sc.run()
    elif os.path.isfile(target):
        sc = Scan(os.path.dirname(target))
        sc.scan_file(target, os.path.basename(target))
    else:
        sc = Scan(target)
        sc.run()
    return sc, tmp


def main():
    args = sys.argv[1:]
    if args and args[0] == "--record":
        rest = args[1:]
        of = None
        if "--of" in rest:
            i = rest.index("--of")
            of = rest[i + 1] if i + 1 < len(rest) else None
            rest = rest[:i] + rest[i + 2:]
        if len(rest) < 2 or rest[1] not in ("통과", "승인", "거부") or (of and not os.path.exists(of)):
            print("사용법: scan.py --record <에셋 이름> <통과|승인|거부> \"메모\" [--of <검토한 경로>]")
            sys.exit(3)
        try:
            record(rest[0], rest[1], rest[2] if len(rest) > 2 else "", of)
        except (zipfile.BadZipFile, ValueError) as e:
            print(f"❌ 지문을 만들 수 없습니다: {e}")
            sys.exit(3)
        return
    as_json = "--json" in args
    diff_name = None
    if "--diff" in args:
        i = args.index("--diff")
        diff_name = args[i + 1] if i + 1 < len(args) else None
        args = args[:i] + args[i + 2:]
    paths = [a for a in args if not a.startswith("--")]
    if len(paths) != 1:
        print(__doc__)
        sys.exit(3)
    target = os.path.abspath(paths[0])
    if not os.path.exists(target):
        print(f"❌ 검사할 경로가 없습니다: {target}")
        sys.exit(3)
    tmp = None
    try:
        sc, tmp = do_scan(target)
        diff = None
        if diff_name:
            diff = diff_against(sc, diff_name)
            if diff is None:
                sc.notes.append(f"'{diff_name}'의 예전 지문 기록이 없어 전체를 검사했습니다.")
        code = report(sc, os.path.basename(target.rstrip("/")) or target, as_json, diff, "--full" in sys.argv)
    except (zipfile.BadZipFile, ValueError) as e:
        print(f"❌ 열 수 없거나 위험한 압축 파일입니다: {e}")
        code = 2
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(code)


if __name__ == "__main__":
    main()
