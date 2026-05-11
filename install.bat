@echo off
setlocal

:: Pfad zu diesem Ordner
set TOOL_DIR=%~dp0
:: Trailing backslash entfernen
set TOOL_DIR=%TOOL_DIR:~0,-1%

:: pythonw.exe finden (kein Konsolenfenster)
for /f "tokens=*" %%i in ('where pythonw.exe 2^>nul') do set PYTHONW=%%i

if "%PYTHONW%"=="" (
    echo [Fehler] pythonw.exe nicht gefunden. Stelle sicher, dass Python installiert ist.
    pause
    exit /b 1
)

echo [Install] Registriere Voice Tool im Task Scheduler...
echo [Install] Pfad: %TOOL_DIR%
echo [Install] Python: %PYTHONW%

schtasks /create ^
  /tn "VoiceTool" ^
  /tr "\"%PYTHONW%\" \"%TOOL_DIR%\main.py\"" ^
  /sc ONLOGON ^
  /rl HIGHEST ^
  /f

if %errorlevel% equ 0 (
    echo.
    echo [OK] Voice Tool wird ab sofort automatisch mit Windows gestartet.
    echo      Tray-Icon erscheint nach dem naechsten Login.
    echo.
    echo Moechtest du es jetzt gleich starten? (J/N)
    set /p START=
    if /i "%START%"=="J" (
        start "" "%PYTHONW%" "%TOOL_DIR%\main.py"
        echo [OK] Voice Tool gestartet.
    )
) else (
    echo [Fehler] Task Scheduler Eintrag konnte nicht erstellt werden.
)

pause
