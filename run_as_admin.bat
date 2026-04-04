@echo off
title Network Packet Analyzer
color 0E

echo ============================================================
echo    NETWORK PACKET ANALYZER - EDUCATIONAL TOOL
echo ============================================================
echo.
echo [*] This will run the packet analyzer as Administrator
echo [*] Please accept the UAC prompt when it appears
echo.

timeout /t 2 /nobreak > nul

powershell -Command "Start-Process python -ArgumentList 'main5.py' -Verb RunAs"

if %errorlevel% equ 0 (
    echo [✓] Packet analyzer launched successfully!
) else (
    echo [✗] Failed to launch. Make sure main5.py exists.
)

echo.
echo Press any key to close this window...
pause > nul