@echo off
setlocal
title Snipaste 2.11.3 Pro - One Click Activation
cd /d "%~dp0"
chcp 437 >nul 2>&1

echo ============================================================
echo   Snipaste 2.11.3 Pro  -  One Click Activation
echo ============================================================
echo.

if not exist "SnipasteKeygen.exe" goto NOKEYGEN
if not exist "Snipaste.exe" goto NOAPP

echo [STEP 1] Opening keygen window...
echo.
echo   In that window do 3 clicks:
echo     1) [ Generate ]
echo     2) [ Copy     ]
echo     3) close the window
echo.
start "" /wait "SnipasteKeygen.exe"

if not exist "license_code.txt" (
    echo.
    echo   WARNING: license_code.txt not found.
    echo   Did you click [ Generate ] in that window?
    echo   You can still open it again: double-click SnipasteKeygen.exe
    echo.
)

echo [STEP 2] Starting Snipaste...
tasklist /fi "imagename eq Snipaste.exe" 2>nul | find /i "Snipaste.exe" >nul
if errorlevel 1 (
    start "" "Snipaste.exe"
    timeout /t 2 >nul
    echo   started.
) else (
    echo   already running.
)

echo.
echo [STEP 3] Activate - 4 actions:
echo.
echo     1. Tray area bottom-right (maybe under ^ arrow)
echo     2. RIGHT-CLICK Snipaste icon  -^>  [Unlock Pro]
echo     3. Bottom-left of dialog:  [Offline Activation]
echo     4. Ctrl+V in the box, then [Activate]
echo.
echo   Success text: Snipaste 2 Pro activated
echo.
echo ============================================================
echo   Then: quit Snipaste from tray, open again. Done.
echo ============================================================
echo.
pause
exit /b 0

:NOKEYGEN
echo   ERROR: SnipasteKeygen.exe missing from this folder.
echo   Extract the WHOLE zip. Do not copy single files out.
echo.
pause
exit /b 1

:NOAPP
echo   ERROR: Snipaste.exe missing from this folder.
echo   Extract the WHOLE zip. Do not copy single files out.
echo.
pause
exit /b 1
