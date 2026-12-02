# Setup venv for the clipper agent (Windows). Usage:
#   powershell -ExecutionPolicy Bypass -File setup.ps1 [-Dir D:\CLAUDE\kerja\clippersfarm]
param([string]$Dir = "D:\CLAUDE\kerja\clippersfarm")
$ErrorActionPreference = "Stop"
if (-not (Test-Path "D:\")) { Write-Error "Drive D: tiada. Berhenti dan tanya dulu."; exit 1 }
New-Item -ItemType Directory -Force -Path $Dir | Out-Null
Set-Location $Dir
if (-not (Test-Path ".venv")) { py -3 -m venv .venv }
.\.venv\Scripts\python -m pip install -q --upgrade pip
.\.venv\Scripts\python -m pip install -q faster-whisper yt-dlp gdown opencv-python-headless numpy
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Write-Warning "ffmpeg tiada dalam PATH: winget install Gyan.FFmpeg" }
Write-Host "OK venv: $Dir\.venv  (python: $Dir\.venv\Scripts\python.exe)"
