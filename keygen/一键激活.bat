@echo off
chcp 65001 >nul
title Snipaste 2.11.3 专业版 — 一键激活助手
cd /d "%~dp0"

echo ============================================================
echo   Snipaste 2.11.3 专业版  一键激活助手
echo ============================================================
echo.

echo [第 1 步] 生成本机授权码...
echo.
if not exist "SnipasteKeygen.exe" (
    echo   错误: 找不到 SnipasteKeygen.exe
    echo   请确认本文件与 SnipasteKeygen.exe 在同一目录
    pause
    exit /b 1
)

start "" /wait "SnipasteKeygen.exe"
echo.
echo   注册机窗口已打开。请在里面点【生成授权码】，再点【复制到剪贴板】。
echo   完成后关闭那个窗口，回到这里按任意键继续。
echo.
pause >nul

echo.
echo [第 2 步] 启动 Snipaste...
if not exist "Snipaste.exe" (
    echo   错误: 找不到 Snipaste.exe
    pause
    exit /b 1
)

tasklist /fi "imagename eq Snipaste.exe" 2>nul | find /i "Snipaste.exe" >nul
if errorlevel 1 (
    start "" "Snipaste.exe"
    echo   已启动 Snipaste，稍等 2 秒...
    timeout /t 2 >nul
) else (
    echo   Snipaste 已在运行。
)

echo.
echo [第 3 步] 激活（照着做，4 个小动作）:
echo.
echo     1. 看屏幕右下角托盘区，找到 Snipaste 图标（蓝色小方块，可能在 ^ 里）
echo     2. 右键那个图标 ^-^ 点【解锁专业版】
echo     3. 弹窗左下角点【离线激活】
echo     4. 在大输入框里按 Ctrl+V 粘贴，再点右下【激活】
echo.
echo   看到「Snipaste 2 专业版已激活」就成功了！
echo.
echo ============================================================
echo   完成后，右键托盘图标退出 Snipaste，再重新打开一次即可。
echo ============================================================
echo.
pause
