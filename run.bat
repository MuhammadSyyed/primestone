@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo.
echo  PrimeStone Property Solutions — starting one app
echo  Open: http://127.0.0.1:8000
echo.

call "%~dp0scripts\_run-app.bat"
endlocal
