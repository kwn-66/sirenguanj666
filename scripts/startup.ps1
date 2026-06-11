# sirenguanj666 autostart script (v4 - mutex lock, no duplicate processes)
$LogFile = "E:\sirenguanj666\data\logs\startup.log"
$LockFile = "E:\sirenguanj666\data\logs\startup.lock"
$LogDir = "E:\sirenguanj666\data\logs"

if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir -Force | Out-Null
}

function Write-Log($msg) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$ts | $msg" | Add-Content -Path $LogFile -Encoding UTF8
}

# === MUTEX: prevent duplicate execution ===
if (Test-Path $LockFile) {
    $lockAge = (Get-Date) - (Get-Item $LockFile).LastWriteTime
    if ($lockAge.TotalSeconds -lt 120) {
        Write-Log "Mutex active (${lockAge}s ago), skipping"
        exit 0
    }
    Write-Log "Mutex expired (${lockAge}s ago), continuing"
}
"" | Set-Content -Path $LockFile -Encoding UTF8

Write-Log "=== Startup v4 Start ==="

$PyW = "C:\Users\lenovo\AppData\Local\Programs\Python\Python311\pythonw.exe"
if (-not (Test-Path $PyW)) {
    Write-Log "ERROR: pythonw not found: $PyW"
    $PyW = "pythonw.exe"
}
Write-Log "pythonw: $PyW"

$InstDir = "E:\sirenguanj666\instances"

$apps = @(
    @{Name="task";       Path="$InstDir\task\proxy_launcher.py";      Dir="$InstDir\task"},
    @{Name="emotion";    Path="$InstDir\emotion\proxy_launcher.py";   Dir="$InstDir\emotion"},
    @{Name="fitness";    Path="$InstDir\fitness\proxy_launcher.py";   Dir="$InstDir\fitness"},
    @{Name="notify";     Path="$InstDir\notify\proxy_launcher.py";    Dir="$InstDir\notify"},
    @{Name="supervisor"; Path="$InstDir\supervisor\bridge.py";        Dir="$InstDir\supervisor"},
    @{Name="manager";    Path="E:\sirenguanj666\manager\app.py";      Dir="E:\sirenguanj666\manager"}
)

foreach ($app in $apps) {
    if (-not (Test-Path $app.Path)) {
        Write-Log "SKIP $($app.Name): script not found"
        continue
    }

    $scriptName = Split-Path $app.Path -Leaf
    $keyword = $app.Name
    $alreadyRunning = $false

    try {
        $found = Get-WmiObject Win32_Process -Filter "name='pythonw.exe'" -ErrorAction Stop | Where-Object {
            $_.CommandLine -like "*$scriptName*" -and $_.CommandLine -like "*$keyword*"
        }
        if ($found) {
            Write-Log "SKIP $($app.Name): already running (PID $($found.ProcessId))"
            $alreadyRunning = $true
        }
    } catch {
        Write-Log "WARN: cannot check $($app.Name) status: $_"
    }

    if (-not $alreadyRunning) {
        Write-Log "START $($app.Name) ..."
        try {
            Start-Process -FilePath $PyW -ArgumentList $app.Path -WorkingDirectory $app.Dir -WindowStyle Hidden
            Write-Log "  OK $($app.Name)"
            Start-Sleep -Seconds 2
        } catch {
            Write-Log "  FAIL $($app.Name): $_"
        }
    }
}

Write-Log "=== Startup v4 Done ==="
