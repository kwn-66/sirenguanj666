@echo off
chcp 65001 >nul
title 私人家管666 — 启动中...

echo ========================================
echo   私人家管666 — 智能体团队启动
echo ========================================
echo.

set BASE=E:\sirenguanj666
set PYTHON=python
set COW=%BASE%\CowAgent

echo [1/5] 注入配置...
cd /d %BASE%
%PYTHON% scripts\inject_config.py
if %errorlevel% neq 0 (
    echo ❌ 配置注入失败，请检查 config/.env
    pause
    exit /b 1
)
echo.

echo [2/5] 启动 任务助手 (端口 9899)...
start "🤖任务助手" /MIN cmd /c "cd /d %BASE%\instances\task && %PYTHON% %COW%\app.py"
echo    ✅ 任务助手已启动

timeout /t 2 /nobreak >nul

echo [3/5] 启动 情感顾问 (端口 9898)...
start "💝情感顾问" /MIN cmd /c "cd /d %BASE%\instances\emotion && %PYTHON% %COW%\app.py"
echo    ✅ 情感顾问已启动

timeout /t 2 /nobreak >nul

echo [4/5] 启动 健身教练 (端口 9897)...
start "💪健身教练" /MIN cmd /c "cd /d %BASE%\instances\fitness && %PYTHON% %COW%\app.py"
echo    ✅ 健身教练已启动

timeout /t 2 /nobreak >nul

echo [5/5] 启动 资讯推送 (端口 9896)...
start "📢资讯推送" /MIN cmd /c "cd /d %BASE%\instances\notify && %PYTHON% %COW%\app.py"
echo    ✅ 资讯推送已启动

echo.
echo ========================================
echo   ✅ 全部启动完成！
echo.
echo   🤖 任务助手: http://localhost:9899
echo   💝 情感顾问: http://localhost:9898
echo   💪 健身教练: http://localhost:9897
echo   📢 资讯推送: http://localhost:9896
echo.
echo   关闭本窗口不会停止服务
echo   要停止所有服务请运行 stop_all.bat
echo ========================================
echo.

timeout /t 5 /nobreak >nul
exit
