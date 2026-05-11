@echo off
cd /d "%~dp0"
net session >nul 2>&1
if %errorLevel% == 0 goto :run
echo Starte als Administrator...
powershell -Command "Start-Process cmd -ArgumentList '/c cd /d ""%~dp0"" && python main.py && pause' -Verb RunAs"
exit /b
:run
python main.py
pause
