@echo off
chcp 65001 >nul
echo ============================================================
echo 私人家管666 - Claude环境快速恢复工具
echo ============================================================
echo.
echo 此脚本将执行以下操作:
echo 1. 清理Git状态
echo 2. 重置网络代理设置
echo 3. 刷新DNS缓存
echo 4. 清理Python缓存
echo.
echo ⚠️  注意: 某些操作可能需要管理员权限
echo ============================================================
echo.

set /p confirm="是否继续? (y/n): "
if /i not "%confirm%"=="y" (
    echo 已取消
    pause
    exit /b
)

echo.
echo [步骤1/5] 清理Git状态...
cd /d "%~dp0"
git reset --hard HEAD >nul 2>&1
git clean -fd >nul 2>&1
echo ✓ Git状态已清理

echo.
echo [步骤2/5] 重置Windows HTTP代理...
netsh winhttp reset proxy >nul 2>&1
echo ✓ Windows HTTP代理已重置

echo.
echo [步骤3/5] 清除环境变量...
setx HTTP_PROXY "" >nul 2>&1
setx HTTPS_PROXY "" >nul 2>&1
setx http_proxy "" >nul 2>&1
setx https_proxy "" >nul 2>&1
echo ✓ 环境变量已清除

echo.
echo [步骤4/5] 刷新DNS和重置网络...
ipconfig /flushdns >nul 2>&1
echo ✓ DNS缓存已刷新

echo.
echo [步骤5/5] 清理Python缓存...
for /r %%d in (__pycache__) do if exist "%%d" rd /s /q "%%d" >nul 2>&1
del /s /q *.pyc >nul 2>&1
echo ✓ Python缓存已清理

echo.
echo ============================================================
echo ✅ 清理完成!
echo ============================================================
echo.
echo 后续步骤:
echo 1. 如果使用cc-switch,请确保代理服务正在运行
echo 2. 检查 config\.env 中的API密钥配置
echo 3. 重启VSCode和Claude插件
echo 4. 如需启用代理,修改proxy_launcher.py中的 USE_PROXY = True
echo.
echo 详细指南请查看: CLAUDE_RECOVERY_GUIDE.md
echo ============================================================
pause
