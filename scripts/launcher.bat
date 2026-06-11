@echo off
:: 私人家管666 — 带代理环境变量的启动器
:: 解决 pythonw 子进程无法识别系统代理的问题

set HTTP_PROXY=http://127.0.0.1:7896
set HTTPS_PROXY=http://127.0.0.1:7896
set http_proxy=http://127.0.0.1:7896
set https_proxy=http://127.0.0.1:7896
set ALL_PROXY=http://127.0.0.1:7896
set all_proxy=http://127.0.0.1:7896
set NO_PROXY=localhost,127.0.0.1,*.local,192.168.*,10.*,172.16.*,172.17.*,172.18.*,172.19.*,172.2*,172.30.*,172.31.*

start "" /MIN pythonw.exe "%~dp0..\instances\%%1\CowAgent\app.py"
