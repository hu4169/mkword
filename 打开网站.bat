@echo off
setlocal
cd /d "%~dp0"

set "PY=C:\Users\35606\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
if not exist "%PY%" (
  echo Python was not found at:
  echo   %PY%
  echo Edit this file and set PY to your own Python installation.
  pause
  exit /b 1
)

rem The site uses /mkword/ URLs (its GitHub Pages project path). Start the bundled
rem preview server, which serves this folder at http://127.0.0.1:7413/mkword/,
rem unless port 7413 is already listening.
netstat -ano -p tcp | findstr /C:":7413 " | findstr /C:"LISTENING" >nul
if errorlevel 1 (
  start "StarSprout Web Server" /min "%PY%" "%~dp0scripts\serve_site.py" --port 7413 --bind 127.0.0.1
  ping -n 2 127.0.0.1 >nul
)

start "" "http://127.0.0.1:7413/mkword/"
exit /b 0
