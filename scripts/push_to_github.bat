@echo off
chcp 65001 >nul
echo ========================================
echo   推送到 GitHub
echo   仓库: github.com/kwn666/sirenguanj666
echo ========================================
echo.
echo 确保 VPN 已打开 (127.0.0.1:7896)...
echo.

set HTTP_PROXY=http://127.0.0.1:7896
set HTTPS_PROXY=http://127.0.0.1:7896
git config --global http.proxy http://127.0.0.1:7896
git config --global https.proxy http://127.0.0.1:7896

cd /d E:\sirenguanj666
git push -u origin master

if %errorlevel% neq 0 (
    echo.
    echo 推送失败！请检查:
    echo 1. VPN 是否已连接
    echo 2. GitHub 仓库 https://github.com/kwn666/sirenguanj666 是否已创建
    echo 3. 如果仓库不存在，先去 github.com/new 创建一个
    echo.
    pause
)
