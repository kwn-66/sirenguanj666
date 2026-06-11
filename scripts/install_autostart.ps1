# 私人家管666 — 安装开机自启（静默后台）
# 以管理员身份运行此脚本

$TaskName = "私人家管666_开机启动"
$ScriptPath = "E:\sirenguanj666\scripts\startup.ps1"

# 删除旧任务（如有）
Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue

# 创建开机自启任务
$Action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-WindowStyle Hidden -ExecutionPolicy Bypass -File `"$ScriptPath`""
$Trigger = New-ScheduledTaskTrigger -AtLogon
$Principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -RunLevel Limited
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)

Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Principal $Principal -Settings $Settings -Description "私人家管666智能体团队静默启动" -Force

Write-Output "✅ 开机自启已安装"
Write-Output ""
Write-Output "任务名称: $TaskName"
Write-Output "触发条件: 用户登录时"
Write-Output "运行模式: 后台静默（无窗口）"
Write-Output ""
Write-Output "下次重启电脑后自动生效"
Write-Output "要手动启动: powershell -File `"$ScriptPath`""
