@echo off
setlocal
pushd "%~dp0" || exit /b 1
chcp 65001 >nul
set "PYTHONUTF8=1"
if not exist ".venv\Scripts\python.exe" goto missing
if not exist ".env" goto missing
if not exist "apps\web\.next\standalone\server.js" goto missing
".venv\Scripts\python.exe" -u ops\windows_local.py %*
set "result=%errorlevel%"
popd
exit /b %result%
:missing
echo Chua du thanh phan. Hay chay setup.bat truoc.
popd
exit /b 1
