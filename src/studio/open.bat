@echo off
cd /d "%~dp0"
if not exist scene.json (
  echo Take the files out of the zip first: right-click the zip and choose Extract All.
  pause
  exit /b
)
set "B="
for /f "tokens=2,*" %%a in ('reg query "HKCR\blendfile\shell\open\command" /ve 2^>nul ^| find "REG_"') do set "B=%%b"
if defined B for /f tokens^=1^ delims^=^" %%a in ("%B%") do set "B=%%a"
if defined B set "B=%B:blender-launcher.exe=blender.exe%"
if defined B if not exist "%B%" set "B="
if not defined B for %%d in (C D E F) do for /d %%p in ("%%d:\Program Files\Blender Foundation\Blender*" "%%d:\Blender*" "%%d:\Program Files (x86)\Steam\steamapps\common\Blender*") do if exist "%%~p\blender.exe" set "B=%%~p\blender.exe"
if not defined B for /f "delims=" %%p in ('where blender 2^>nul') do set "B=%%p"
if not defined B (
  echo I couldn't find Blender. Drag blender.exe into this window, then press Enter.
  set /p "B="
)
set B=%B:"=%
echo Building the scene in Blender. This takes a few seconds.
start "" "%B%" --python "%~dp0scene.py"
