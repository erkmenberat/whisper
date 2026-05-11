@echo off

echo [Uninstall] Entferne Voice Tool aus dem Task Scheduler...

:: Laufende Instanz beenden
taskkill /f /im pythonw.exe >nul 2>&1

schtasks /delete /tn "VoiceTool" /f

if %errorlevel% equ 0 (
    echo [OK] Voice Tool wurde aus dem Autostart entfernt.
) else (
    echo [Hinweis] Kein Eintrag gefunden oder bereits entfernt.
)

pause
