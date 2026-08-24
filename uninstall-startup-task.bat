@echo off
setlocal
schtasks /Delete /F /TN "Torrent Management"
echo.
echo Startup task removed.
