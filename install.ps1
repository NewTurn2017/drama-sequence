$ErrorActionPreference = "Stop"

$RepoUrl = if ($env:DRAMA_SEQUENCE_REPO_URL) { $env:DRAMA_SEQUENCE_REPO_URL } else { "https://github.com/NewTurn2017/drama-sequence" }
$Branch = if ($env:DRAMA_SEQUENCE_BRANCH) { $env:DRAMA_SEQUENCE_BRANCH } else { "main" }
$SkillName = "drama-sequence"
$CodexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
$InstallDir = Join-Path $CodexHome "skills\$SkillName"

function Copy-Skill {
  param([string]$SourceDir)

  $Parent = Split-Path -Parent $InstallDir
  New-Item -ItemType Directory -Force -Path $Parent | Out-Null
  if (Test-Path $InstallDir) {
    Remove-Item -Recurse -Force $InstallDir
  }
  New-Item -ItemType Directory -Force -Path $InstallDir | Out-Null

  $Excluded = @(".git", ".omx", ".pytest_cache", "__pycache__", "tmp", ".DS_Store")
  Get-ChildItem -LiteralPath $SourceDir -Force | Where-Object {
    $Excluded -notcontains $_.Name
  } | ForEach-Object {
    Copy-Item -LiteralPath $_.FullName -Destination $InstallDir -Recurse -Force
  }
}

$LocalInstall = (Test-Path "SKILL.md") -and (Test-Path "references") -and (Test-Path "scripts\drama_image_package.py")

if ($LocalInstall) {
  $SourceDir = (Get-Location).Path
} else {
  $TempDir = Join-Path ([System.IO.Path]::GetTempPath()) ("drama-sequence-" + [System.Guid]::NewGuid().ToString("N"))
  New-Item -ItemType Directory -Force -Path $TempDir | Out-Null
  $ZipPath = Join-Path $TempDir "repo.zip"
  Invoke-WebRequest -Uri "$RepoUrl/archive/refs/heads/$Branch.zip" -OutFile $ZipPath
  Expand-Archive -Path $ZipPath -DestinationPath $TempDir -Force
  $SourceDir = Join-Path $TempDir "$SkillName-$Branch"
}

Copy-Skill -SourceDir $SourceDir

$Python = Get-Command py -ErrorAction SilentlyContinue
if ($Python) {
  & py "$InstallDir\scripts\drama_image_package.py" package --sample --scene-limit 1 --out "$InstallDir\output\drama-sequence\install-smoke" --mock-images --force | Out-Null
} else {
  $Python = Get-Command python -ErrorAction SilentlyContinue
  if ($Python) {
    & python "$InstallDir\scripts\drama_image_package.py" package --sample --scene-limit 1 --out "$InstallDir\output\drama-sequence\install-smoke" --mock-images --force | Out-Null
  }
}

Write-Host "Installed $SkillName to $InstallDir"
Write-Host "Credit: 여승호(우주먼지)"
