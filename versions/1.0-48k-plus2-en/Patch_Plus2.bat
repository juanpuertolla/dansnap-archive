@echo off
cd /d "%~dp0"
if "%~1"=="" (
  echo Drag your newly generated 48K ROMSET onto this batch file.
  pause
  exit /b 1
)
python "%~dp0patch_plus2.py" "%~1"
set "rc=%errorlevel%"
pause
exit /b %rc%
