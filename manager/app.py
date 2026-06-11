# -*- coding: utf-8 -*-
"""
私人家管666 — 管理控制台 (手机可访问)
纯标准库，零依赖
"""

import subprocess, os, sys, json, time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INSTANCES = os.path.join(BASE, "instances")
PYTHONW = r"C:\Users\lenovo\AppData\Local\Programs\Python\Python311\pythonw.exe"
if not os.path.exists(PYTHONW):
    PYTHONW = "pythonw.exe"

AGENTS = {
    "task":     {"name":"任务助手","emoji":"🤖","script":"proxy_launcher.py","dir":"task","log":"run.log","port":9899},
    "emotion":  {"name":"情感顾问","emoji":"💝","script":"proxy_launcher.py","dir":"emotion","log":"run.log","port":9898},
    "fitness":  {"name":"健身教练","emoji":"💪","script":"proxy_launcher.py","dir":"fitness","log":"run.log","port":9897},
    "notify":   {"name":"推送助手","emoji":"📢","script":"proxy_launcher.py","dir":"notify","log":"run.log","port":9896},
    "supervisor":{"name":"总管","emoji":"🧠","script":"bridge.py","dir":"supervisor","log":"bridge.log","port":None},
}
for k, v in AGENTS.items():
    v["launcher"] = os.path.join(INSTANCES, v["dir"], v["script"])
    v["workdir"]  = os.path.join(INSTANCES, v["dir"])
    v["logpath"]  = os.path.join(INSTANCES, v["dir"], v["log"])

PASSWORD = "666"
HTML_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "index.html")

# =================== 工具函数 ===================

def _cmd(cmd_str):
    try:
        r = subprocess.run(cmd_str, shell=True, capture_output=True, timeout=10)
        out = r.stdout.decode("gbk", errors="replace")
        if not out:
            out = r.stdout.decode("utf-8", errors="replace")
        return out
    except:
        return ""

def _get_all_pids():
    out = _cmd('tasklist /FI "IMAGENAME eq pythonw.exe" /FO CSV /NH')
    pids_found = []
    for line in out.strip().split("\n"):
        line = line.strip().strip('"')
        if not line or "INFO:" in line:
            continue
        parts = line.split('","')
        if len(parts) >= 2:
            try:
                pids_found.append(int(parts[1]))
            except:
                pass
    # fallback: python.exe
    if not pids_found:
        out = _cmd('tasklist /FI "IMAGENAME eq python.exe" /FO CSV /NH')
        for line in out.strip().split("\n"):
            line = line.strip().strip('"')
            if not line or "INFO:" in line:
                continue
            parts = line.split('","')
            if len(parts) >= 2:
                try:
                    pids_found.append(int(parts[1]))
                except:
                    pass
    result = []
    for pid in pids_found:
        cl = _cmd(f'wmic process where ProcessId={pid} get CommandLine /value')
        cmd = ""
        for l in cl.split("\n"):
            if "CommandLine=" in l:
                cmd = l.split("=", 1)[1].strip()
                break
        result.append((pid, cmd))
    return result

def _find_agent_pid(agent_id):
    for pid, cmd in _get_all_pids():
        if f"instances\\{agent_id}\\" in cmd or f"instances/{agent_id}/" in cmd:
            return pid
    return None

def _get_cpu_mem(pid):
    mem = cpu = 0
    try:
        out = _cmd(f"wmic process where ProcessId={pid} get WorkingSetSize /value")
        for line in out.split("\n"):
            if "WorkingSetSize=" in line:
                try:
                    mem = round(int(line.split("=")[1].strip()) / 1024 / 1024, 1)
                except:
                    pass
                break
    except:
        pass
    return cpu, mem

def _get_process_uptime(pid):
    try:
        out = _cmd(f"wmic process where ProcessId={pid} get CreationDate /value")
        for line in out.split("\n"):
            if "CreationDate=" in line:
                ts_str = line.split("=")[1].strip()[:14]
                dt = time.mktime(time.strptime(ts_str, "%Y%m%d%H%M%S"))
                sec = int(time.time() - dt)
                h, m = divmod(sec // 60, 60)
                return f"{h}时{m}分"
    except:
        pass
    return ""

# =================== HTTP 服务器 ===================

class ManagerHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _is_auth(self):
        return "auth=666ok" in (self.headers.get("Cookie") or "")

    def _send_html(self, html):
        data = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", len(data))
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, code, obj):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", len(data))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(data)

    def _send_login_page(self):
        html = """<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1,user-scalable=no">
<title>家管666</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{background:#0d0d14;display:flex;align-items:center;justify-content:center;min-height:100vh;font-family:-apple-system,"Microsoft YaHei",sans-serif}
.box{background:#1a1a28;padding:36px 24px;border-radius:16px;width:min(320px,90vw);text-align:center}
h2{color:#fff;font-size:1.3rem;margin-bottom:4px}
.sub{color:#888;font-size:.78rem;margin-bottom:24px}
input{width:100%;padding:12px;border:1px solid #333;border-radius:10px;background:#111;color:#fff;font-size:1rem;text-align:center;outline:none}
input:focus{border-color:#4ade80}
button{width:100%;margin-top:14px;padding:12px;background:#166534;color:#4ade80;border:none;border-radius:10px;font-size:.95rem;font-weight:600;cursor:pointer}
button:hover{background:#1a7f3d}
.err{color:#f87171;font-size:.78rem;margin-top:12px;display:none}
</style></head>
<body>
<div class="box">
<h2>🏠 私人家管666</h2>
<div class="sub">管理控制台</div>
<input type="password" id="pw" placeholder="输入密码" autofocus>
<button onclick="doLogin()">进入</button>
<div class="err" id="err">密码错误</div>
</div>
<script>
function doLogin(){
fetch("/api/login?pw="+encodeURIComponent(document.getElementById("pw").value)).then(r=>r.json()).then(d=>{
if(d.ok){document.cookie="auth=666ok;path=/";location.href="/"}
else{document.getElementById("err").style.display="block"}
})
}
document.getElementById("pw").addEventListener("keydown",e=>{if(e.key==="Enter")doLogin()})
</script>
</body></html>"""
        self._send_html(html)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        # 登录接口不需要鉴权
        if path == "/api/login":
            pw = qs.get("pw", [""])[0]
            if pw == PASSWORD:
                return self._send_json(200, {"ok": True})
            return self._send_json(403, {"ok": False, "msg": "密码错误"})

        # 鉴权检查
        if not self._is_auth():
            if path.startswith("/api/"):
                return self._send_json(401, {"ok": False, "msg": "请先登录"})
            return self._send_login_page()

        # ===== 静态页面 =====
        if path == "/" or path == "/index.html":
            try:
                with open(HTML_FILE, "r", encoding="utf-8") as f:
                    html = f.read()
                agents_data = {k: {"name":v["name"],"emoji":v["emoji"],"port":v["port"]} for k,v in AGENTS.items()}
                html = html.replace("{{ agents_json | safe }}", json.dumps(agents_data, ensure_ascii=False))
                return self._send_html(html)
            except Exception as e:
                return self._send_json(500, {"error": str(e)})

        if path.startswith("/static/"):
            fpath = os.path.join(os.path.dirname(HTML_FILE), path.lstrip("/"))
            if os.path.exists(fpath):
                ext = os.path.splitext(fpath)[1]
                ctype = {"css":"text/css","js":"application/javascript","png":"image/png"}.get(ext,"text/plain")
                with open(fpath, "rb") as f:
                    content = f.read()
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", len(content))
                self.end_headers()
                self.wfile.write(content)
                return
            return self._send_json(404, {})

        # ===== API =====
        if path == "/api/status":
            statuses = {}
            for k in AGENTS:
                pid = _find_agent_pid(k)
                s = {"id":k,"name":AGENTS[k]["name"],"emoji":AGENTS[k]["emoji"],"port":AGENTS[k]["port"],"running":pid is not None,"pid":pid,"cpu":0,"memory_mb":0,"uptime":""}
                if pid:
                    cpu, mem = _get_cpu_mem(pid)
                    s["cpu"] = cpu
                    s["memory_mb"] = mem
                    s["uptime"] = _get_process_uptime(pid)
                statuses[k] = s
            return self._send_json(200, statuses)

        for prefix, action in [("/api/start/","start"),("/api/stop/","stop"),("/api/log/","log")]:
            if path.startswith(prefix):
                agent_id = path[len(prefix):]
                if agent_id not in AGENTS:
                    return self._send_json(404, {"ok":False,"msg":"未知"})

                if action == "start":
                    if _find_agent_pid(agent_id):
                        return self._send_json(200, {"ok":True,"msg":f"{AGENTS[agent_id]['name']} 已在运行"})
                    if not os.path.exists(AGENTS[agent_id]["launcher"]):
                        return self._send_json(500, {"ok":False,"msg":"脚本不存在"})
                    try:
                        p = subprocess.Popen([PYTHONW, AGENTS[agent_id]["launcher"]],cwd=AGENTS[agent_id]["workdir"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
                        return self._send_json(200, {"ok":True,"msg":f"{AGENTS[agent_id]['name']} 已启动 (PID {p.pid})"})
                    except Exception as e:
                        return self._send_json(500, {"ok":False,"msg":str(e)})

                elif action == "stop":
                    pid = _find_agent_pid(agent_id)
                    if not pid:
                        return self._send_json(200, {"ok":True,"msg":f"{AGENTS[agent_id]['name']} 未在运行"})
                    try:
                        _cmd(f"taskkill /PID {pid} /F")
                        return self._send_json(200, {"ok":True,"msg":f"{AGENTS[agent_id]['name']} 已停止"})
                    except Exception as e:
                        return self._send_json(500, {"ok":False,"msg":str(e)})

                elif action == "log":
                    n = int(qs.get("lines", [50])[0])
                    logpath = AGENTS[agent_id]["logpath"]
                    try:
                        if os.path.exists(logpath):
                            with open(logpath, "rb") as f:
                                raw = f.read()
                            lines = raw.decode("utf-8",errors="replace").strip().split("\n")[-n:]
                            return self._send_json(200, {"ok":True,"lines":lines})
                        return self._send_json(200, {"ok":True,"lines":[]})
                    except Exception as e:
                        return self._send_json(500, {"ok":False,"msg":str(e)})

        return self._send_json(404, {})


def run():
    server = HTTPServer(("0.0.0.0", 9895), ManagerHandler)
    print("=" * 50)
    print("  私人家管666 — 管理控制台")
    print("  电脑: http://127.0.0.1:9895")
    print("  手机: http://172.17.12.15:9895")
    print("  密码: 666")
    print("=" * 50)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()

if __name__ == "__main__":
    run()
