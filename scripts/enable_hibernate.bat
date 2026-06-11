@echo off
:: 启用休眠 + 设置关机唤醒
echo 正在启用休眠...
powercfg /hibernate on
if %errorlevel% neq 0 (
    echo 需要管理员权限，正在重新启动...
    powershell -Command "Start-Process '%0' -Verb RunAs"
    exit /b
)

echo.
echo ========================================
echo   休眠已启用！
echo   现在可以用"休眠"代替"关机"
echo   电脑完全断电 + 定时能唤醒
echo ========================================
echo.
echo 使用方法：Win+X → U → H (休眠)
pause
