@echo off
chcp 65001 >nul
title 私人家管666 — 停止中...

echo ========================================
echo   停止所有智能体服务
echo ========================================
echo.

echo 正在关闭 任务助手...
taskkill /FI "WINDOWTITLE eq 🤖任务助手*" /T /F 2>nul
echo 正在关闭 情感顾问...
taskkill /FI "WINDOWTITLE eq 💝情感顾问*" /T /F 2>nul
echo 正在关闭 健身教练...
taskkill /FI "WINDOWTITLE eq 💪健身教练*" /T /F 2>nul
echo 正在关闭 资讯推送...
taskkill /FI "WINDOWTITLE eq 📢资讯推送*" /T /F 2>nul

echo.
echo 强制关闭所有 python 进程（占用 9896-9899 端口）...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":9899" ^| findstr "LISTENING"') do taskkill /PID %%a /F 2>nul
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":9898" ^| findstr "LISTENING"') do taskkill /PID %%a /F 2>nul
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":9897" ^| findstr "LISTENING"') do taskkill /PID %%a /F 2>nul
for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":9896" ^| findstr "LISTENING"') do taskkill /PID %%a /F 2>nul

echo.
echo ✅ 全部已停止
timeout /t 3 /nobreak >nul
exit
