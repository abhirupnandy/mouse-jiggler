$ErrorActionPreference = "Stop"

if (-not (Test-Path ".venv\\Scripts\\python.exe")) {
    uv venv --seed
}

.venv\\Scripts\\python.exe -m pip install -r requirements.txt pyinstaller
.venv\\Scripts\\pyinstaller.exe --noconfirm --clean --onefile --windowed --name MouseJiggler mouse_jiggler.py
Write-Host "Built dist\\MouseJiggler.exe"
