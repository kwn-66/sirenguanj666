Set WshShell = CreateObject("WScript.Shell")

' 私人家管666 — 静默后台启动脚本
' 不弹任何窗口，全部在后台运行

Base = "E:\sirenguanj666"
CowApp = Base & "\CowAgent\app.py"

' 启动四个实例
WshShell.Run "pythonw """ & CowApp & """", 0, False
WScript.Sleep 2000

WshShell.Run "pythonw """ & CowApp & """", 0, False
WScript.Sleep 2000

WshShell.Run "pythonw """ & CowApp & """", 0, False
WScript.Sleep 2000

WshShell.Run "pythonw """ & CowApp & """", 0, False

' pythonw.exe 无窗口运行，不需要额外隐藏
