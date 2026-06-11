@echo off
title 设置每天早上7:30自动唤醒
echo ========================================
echo   私人家管666 — 7:30 自动唤醒设置
echo ========================================
echo.
echo 正在创建计划任务...

schtasks /Create /TN "WakeUp_730AM" /TR "powershell.exe -NoProfile -Command exit 0" /SC DAILY /ST 07:30 /RU SYSTEM /RL HIGHEST /F /IT
if %errorlevel% neq 0 (
    echo.
    echo 需要管理员权限，正在重新启动...
    powershell -Command "Start-Process '%0' -Verb RunAs"
    exit /b
)

echo.
echo [OK] 计划任务已创建
echo.

:: 启用唤醒定时器
powercfg /setacvalueindex scheme_current sub_sleep bd3b718a-0680-4d9d-8ab2-9d2246a4fa69 1
powercfg /setdcvalueindex scheme_current sub_sleep bd3b718a-0680-4d9d-8ab2-9d2246a4fa69 1
powercfg /setactive scheme_current

echo [OK] 唤醒定时器已启用
echo.
echo ========================================
echo   设置完成！
echo   每天 7:30 电脑会自动从睡眠中唤醒
echo.
echo   使用方法：晚上把电脑睡眠（别关机）
echo   第二天早上7:30自动开机
echo ========================================
pause
