# MY-AI-TOOLKIT 윈도우용 설치 (PowerShell)
#
# 하는 일 (install.sh와 같은 순서)
#   1) 툴킷 폴더를 깃허브에서 내려받음 (이미 있으면 최신으로 갱신)
#   2) skills\ 안의 vit- 스킬을 ~\.claude\skills 에 복사
#   3) files\claude-routing.md(요청 -> 스킬 안내표)를 ~\.claude\CLAUDE.md 에 등록
#
# 사용법 (PowerShell에서)
#   powershell -ExecutionPolicy Bypass -File install.ps1            설치 또는 업데이트
#   powershell -ExecutionPolicy Bypass -File install.ps1 -DryRun    바꾸지 않고 무엇을 할지만 보여줌
#   powershell -ExecutionPolicy Bypass -File install.ps1 -WithSkills  플러그인으로 이미 등록돼 있어도 스킬 복사를 강제로 함
#
# 안전 장치
#   - 플러그인(my-ai-toolkit)으로 이미 등록돼 있으면 스킬 복사는 건너뜁니다. (중복 방지)
#   - ~\.claude\skills 안에서 'vit-'로 시작하는 폴더만 건드립니다.
#   - CLAUDE.md는 표시(<!-- MY-AI-TOOLKIT:START/END -->) 사이만 쓰고, 바꾸기 전에 .bak 백업을 만듭니다.
#   - 비밀번호·토큰을 묻거나 저장하지 않습니다.
#   - 스킬이 쓰는 프로그램(ffmpeg 등) 설치와 files\install-extras.sh 는 하지 않습니다. (맥·리눅스 전용)
param(
  [switch]$DryRun,
  [switch]$WithSkills,
  [string]$ToolkitDir = "",
  [string]$ClaudeHome = ""
)
$ErrorActionPreference = "Stop"
$RepoUrl = if ($env:TOOLKIT_REPO_URL) { $env:TOOLKIT_REPO_URL } else { "https://github.com/hanvit310v-star/my-ai-toolkit.git" }
if (-not $ClaudeHome) { $ClaudeHome = Join-Path $HOME ".claude" }
$SkillsDir = Join-Path $ClaudeHome "skills"
$ClaudeMd  = Join-Path $ClaudeHome "CLAUDE.md"
$Utf8 = New-Object System.Text.UTF8Encoding($false)   # BOM 없는 UTF-8 (한글 깨짐 방지)

function Say($m) { Write-Host $m }
function Fail($m) { Write-Host "X 설치 실패: $m"; exit 1 }

# 이 파일이 이미 툴킷 폴더 안에 있으면 그 폴더를 씁니다.
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
if (Test-Path (Join-Path $Here "MY-AI-TOOLKIT.md")) { $Dest = $Here }
elseif ($ToolkitDir) { $Dest = $ToolkitDir }
else { $Dest = Join-Path $HOME "MY-AI-TOOLKIT" }

Say "1/3 툴킷 폴더 준비: $Dest"
if (Test-Path (Join-Path $Dest ".git")) {
  if (-not $DryRun) { git -C $Dest pull -q --ff-only origin main; if ($LASTEXITCODE -ne 0) { Say "   (!) 최신 내용을 받지 못했어요. 지금 있는 내용으로 계속합니다." } }
}
elseif (Test-Path (Join-Path $Dest "MY-AI-TOOLKIT.md")) {
  Say "   이미 툴킷 폴더가 있어 그대로 씁니다."
}
elseif ((Test-Path $Dest) -and (Get-ChildItem $Dest -Force | Select-Object -First 1)) {
  Fail "$Dest 폴더에 다른 파일이 들어 있어 덮어쓰지 않고 멈춥니다. -ToolkitDir 로 다른 경로를 지정하세요."
}
else {
  if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Fail "git 프로그램이 없습니다. https://git-scm.com 에서 설치한 뒤 다시 실행하세요." }
  if ($DryRun) { Say "   (미리보기) git clone $RepoUrl $Dest" }
  else { git clone -q $RepoUrl $Dest; if ($LASTEXITCODE -ne 0) { Fail "깃허브에서 내려받지 못했습니다. 인터넷 연결과 저장소 주소를 확인하세요." } }
}

Say "2/3 vit- 스킬을 Claude Code에 등록: $SkillsDir"
$count = 0
$PluginsJson = if ($env:CLAUDE_PLUGINS_JSON) { $env:CLAUDE_PLUGINS_JSON } else { Join-Path $ClaudeHome "plugins\installed_plugins.json" }
$SkipCopy = $false
if (-not $WithSkills -and (Test-Path $PluginsJson) -and (Select-String -Path $PluginsJson -Pattern "my-ai-toolkit" -Quiet)) {
  $SkipCopy = $true
  Say "   이미 플러그인(my-ai-toolkit)으로 등록돼 있어 스킬 복사는 건너뜁니다. (중복 방지 · 강제하려면 -WithSkills)"
}
if (-not $DryRun -and -not $SkipCopy) { New-Item -ItemType Directory -Force -Path $SkillsDir | Out-Null }
$skillDirs = if ($SkipCopy) { @() } else { Get-ChildItem (Join-Path $Dest "skills") -Directory -Filter "vit-*" -ErrorAction SilentlyContinue }
$skillDirs | ForEach-Object {
  if (Test-Path (Join-Path $_.FullName "SKILL.md")) {
    $target = Join-Path $SkillsDir $_.Name
    if ($DryRun) { Say "   (미리보기) 복사: $($_.Name)" }
    else {
      if (Test-Path $target) { Remove-Item -Recurse -Force $target }
      Copy-Item -Recurse -Force $_.FullName $target
    }
    $count++
  }
}
Say "   스킬 ${count}개 처리"

Say "3/3 요청 -> 스킬 안내표를 Claude 전체 설정에 등록: $ClaudeMd"
$Routing = Join-Path $Dest "files\claude-routing.md"
$MStart = "<!-- MY-AI-TOOLKIT:START (자동 관리 구간 — 이 두 줄 사이는 install이 갱신합니다) -->"
$MEnd   = "<!-- MY-AI-TOOLKIT:END -->"
if (-not (Test-Path $Routing)) { Say "   안내표 파일(files\claude-routing.md)이 없어 건너뜁니다." }
elseif ($DryRun) { Say "   (미리보기) 기존 CLAUDE.md 백업 후, 표시 사이에 안내표를 넣거나 갱신합니다." }
else {
  $block = $MStart + "`n" + ([IO.File]::ReadAllText($Routing, $Utf8).TrimEnd()) + "`n" + $MEnd
  if (Test-Path $ClaudeMd) {
    Copy-Item -Force $ClaudeMd "$ClaudeMd.bak"
    $old = [IO.File]::ReadAllText($ClaudeMd, $Utf8)
    $pattern = "(?s)<!-- MY-AI-TOOLKIT:START.*?<!-- MY-AI-TOOLKIT:END -->"
    if ($old -match $pattern) {
      $new = [regex]::Replace($old, $pattern, { param($m) $block })
      Say "   기존 안내표를 최신으로 갱신했습니다. (백업: CLAUDE.md.bak)"
    } else {
      $new = $old.TrimEnd() + "`n`n" + $block + "`n"
      Say "   기존 CLAUDE.md 끝에 안내표를 추가했습니다. (백업: CLAUDE.md.bak)"
    }
  } else {
    $new = $block + "`n"
    Say "   CLAUDE.md를 새로 만들어 안내표를 넣었습니다."
  }
  [IO.File]::WriteAllText($ClaudeMd, $new, $Utf8)
}

if ($DryRun) { Say "OK 미리보기 끝 - 아무것도 바뀌지 않았습니다." }
else { Say "OK 설치 완료 - Claude Code를 새로 열고 /vit 를 입력했을 때 목록이 보이면 성공입니다." }
