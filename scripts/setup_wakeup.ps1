$TaskName = "WakeUp_730AM"
$ResultFile = "E:\sirenguanj666\data\logs\wakeup_result.txt"
$LogDir = Split-Path $ResultFile
if (-not (Test-Path $LogDir)) { New-Item -ItemType Directory -Path $LogDir -Force | Out-Null }

"=== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') ===" | Out-File $ResultFile

# 1. 删除旧任务
Unregister-ScheduledTask -TaskName $TaskName -Confirm:$false -ErrorAction SilentlyContinue
"Step 1: 旧任务已清理" | Out-File $ResultFile -Append

# 2. 创建唤醒任务
try {
    $Action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument "-NoProfile -Command exit 0"
    $Trigger = New-ScheduledTaskTrigger -Daily -At "07:30"
    $Settings = New-ScheduledTaskSettingsSet `
        -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries `
        -StartWhenAvailable `
        -WakeToRun `
        -ExecutionTimeLimit (New-TimeSpan -Hours 1)
    $Principal = New-ScheduledTaskPrincipal -UserId "SYSTEM" -LogonType ServiceAccount -RunLevel Highest

    Register-ScheduledTask -TaskName $TaskName `
        -Action $Action `
        -Trigger $Trigger `
        -Principal $Principal `
        -Settings $Settings `
        -Description "每天早上7:30唤醒电脑" -Force
    "Step 2: 任务已创建 | State: $((Get-ScheduledTask -TaskName $TaskName).State)" | Out-File $ResultFile -Append
    $info = Get-ScheduledTaskInfo -TaskName $TaskName -ErrorAction SilentlyContinue
    "NextRun: $($info.NextRunTime)" | Out-File $ResultFile -Append
} catch {
    "Step 2 FAILED: $_" | Out-File $ResultFile -Append
}

# 3. 启用电源唤醒定时器
try {
    $subgroup = '{bd3b718a-0680-4d9d-8ab2-9d2246a4fa69}'
    $setting  = '{bd3b718a-0680-4d9d-8ab2-9d2246a4fa69}'
    powercfg /setacvalueindex scheme_current sub_sleep bd3b718a-0680-4d9d-8ab2-9d2246a4fa69 1
    powercfg /setdcvalueindex scheme_current sub_sleep bd3b718a-0680-4d9d-8ab2-9d2246a4fa69 1
    powercfg /setactive scheme_current
    "Step 3: 唤醒定时器已启用" | Out-File $ResultFile -Append
} catch {
    "Step 3 FAILED: $_" | Out-File $ResultFile -Append
}

# 4. 验证
"--- Final Status ---" | Out-File $ResultFile -Append
$t = Get-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue
if ($t) { "Task: $($t.TaskName) | State: $($t.State) | WakeToRun: $($t.Settings.WakeToRun)" | Out-File $ResultFile -Append }
else { "Task NOT CREATED" | Out-File $ResultFile -Append }
powercfg /waketimers 2>&1 | Out-File $ResultFile -Append
"DONE" | Out-File $ResultFile -Append
