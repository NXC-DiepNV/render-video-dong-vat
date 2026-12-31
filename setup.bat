@echo off
setlocal
pushd "%~dp0" || exit /b 1
chcp 65001 >nul
set "PYTHONUTF8=1"
if /i "%~1"=="--check" goto check
set "PS_EXE=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not exist "%PS_EXE%" set "PS_EXE=powershell.exe"
"%PS_EXE%" -NoLogo -NoProfile -ExecutionPolicy RemoteSigned -File "%CD%\ops\windows_bootstrap.ps1"
goto finish
:check
if not exist ".venv\Scripts\python.exe" (
  echo Chua cai Python. Chay setup.bat truoc.
  popd
  exit /b 1
)
".venv\Scripts\python.exe" -B ops\windows_setup.py --check
:finish
set "result=%errorlevel%"
popd
exit /b %result%
