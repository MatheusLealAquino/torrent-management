@echo off
setlocal
cd /d "%~dp0"
schtasks /Create /F /SC ONLOGON /TN "Torrent Management" /TR "\"%CD%\run.bat\"" /RL LIMITED
echo.
echo Startup task installed. The server will start when this Windows user logs in.
