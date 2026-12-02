# Mouse Jiggler for Windows

Minimal Windows desktop mouse jiggler with X/Y offsets, an interval, and a Stop shortcut.

## Run from source

```powershell
uv venv --seed
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe mouse_jiggler.py
```

Or activate the environment with `.venv\Scripts\Activate.ps1` and run `python mouse_jiggler.py`.

`X` and `Y` are relative movement offsets in pixels. Use **Pick screen coordinates** to hide the app and click a point on the screen; that point becomes an absolute target. `Ctrl+C` stops the jiggler while the app is focused.

## Build the Windows executable

On Windows PowerShell:

```powershell
uv venv --seed
.venv\\Scripts\\python.exe -m pip install -r requirements.txt pyinstaller
.venv\\Scripts\\pyinstaller.exe --noconfirm --clean --onefile --windowed --name MouseJiggler mouse_jiggler.py
```

The executable is written to `dist\\MouseJiggler.exe`.

The app supports two coordinate modes:

- Enter X/Y manually for relative movement in pixels.
- Choose **Pick screen coordinates**, then click anywhere on screen to set an absolute target point.

## GitHub build

The workflow in `.github/workflows/build-windows.yml` builds the executable on every push and pull request. Download it from the workflow’s **Artifacts** section. To attach an `.exe` to a GitHub Release, push a version tag:

```bash
git tag v1.0.0
git push origin v1.0.0
```
