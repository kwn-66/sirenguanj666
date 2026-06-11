#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""总管桥接器 v2 — 异步回复 + 对话上下文缓存"""

import json, os, sys, threading, time, uuid, subprocess
import websocket

BOT_ID = "YOUR_BOT_ID"
BOT_SECRET = "YOUR_BOT_SECRET"
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bridge.log")

def log(msg):
    timestamp = time.strftime("%H:%M:%S")
    line = f"[{timestamp}] {msg}"
    print(line, flush=True)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except:
        pass

WECOM_WS_URL = "wss://openws.work.weixin.qq.com"
HEARTBEAT_INTERVAL = 15
RECONNECT_DELAY = 5
CLAUDE_TIMEOUT = 120

SYS_PROMPT = "你是私人家管666团队的总管，由 Claude Code 驱动。你的团队有4个成员：任务助手（技术执行）、情感顾问（倾听共情）、健身教练（训练饮食）、推送助手（信息查询）。你负责拆解复杂任务、联网搜索、协调多Agent。回复简洁清晰、用中文。"

class SupervisorBridge:
    def __init__(self):
        self.ws = None
        self.connected = False
        self.subscribed = False
        self.stop_event = threading.Event()
        self.seen_msgs = set()
        self.reply_lock = threading.Lock()
        # 缓存最近 20 轮对话
        self.history = []
        self.max_history = 20

    def run(self):
        while not self.stop_event.is_set():
            try:
                self._connect_ws()
            except Exception as e:
                log(f"Connection error: {e}")
            if not self.stop_event.is_set():
                self.stop_event.wait(RECONNECT_DELAY)

    def _connect_ws(self):
        self.subscribed = False
        self.connected = False

        def on_open(ws):
            log("WebSocket connected")
            ws.send(json.dumps({"cmd": "aibot_subscribe", "headers": {"req_id": uuid.uuid4().hex[:16]}, "body": {"bot_id": BOT_ID, "secret": BOT_SECRET}}))

        def on_message(ws, raw):
            try:
                data = json.loads(raw if isinstance(raw, str) else raw.decode("utf-8", errors="replace"))
            except:
                return

            cmd = data.get("cmd", "")
            errcode = data.get("errcode")

            if cmd == "" and errcode == 0 and not self.subscribed:
                self.subscribed = True
                self.connected = True
                log("Subscribe OK — 总管已就绪")
                self._start_heartbeat()
                return
            elif cmd == "" and errcode is not None and errcode != 0:
                log(f"Subscribe FAIL: {errcode} {data.get('errmsg','')}")
                return

            if cmd == "aibot_msg_callback":
                self._handle_msg(data)

        def on_error(ws, error):
            log(f"WS error: {error}")

        def on_close(ws, code, msg):
            log(f"WS closed: {code}")
            self.connected = False
            self.subscribed = False

        self.ws = websocket.WebSocketApp(WECOM_WS_URL, on_open=on_open, on_message=on_message, on_error=on_error, on_close=on_close)
        self.ws.run_forever(ping_interval=0)

    def _start_heartbeat(self):
        def loop():
            while not self.stop_event.is_set() and self.connected:
                self.stop_event.wait(HEARTBEAT_INTERVAL)
                if self.connected:
                    try:
                        self.ws.send(json.dumps({"cmd": "ping", "headers": {"req_id": uuid.uuid4().hex[:16]}}))
                    except:
                        break
        threading.Thread(target=loop, daemon=True).start()

    def _handle_msg(self, data):
        body = data.get("body", {})
        msg_id = body.get("msgid", "")
        if msg_id in self.seen_msgs:
            return
        self.seen_msgs.add(msg_id)
        if len(self.seen_msgs) > 10000:
            self.seen_msgs.clear()

        msgtype = body.get("msgtype", "text")
        if msgtype == "event":
            return

        text = ""
        if msgtype == "text":
            text = (body.get("text") or {}).get("content", "")
        elif msgtype == "image":
            text = "[图片]"
        if not text.strip():
            return

        req_id = data.get("headers", {}).get("req_id", "")
        user = body.get("from", {}).get("userid", "unknown")
        log(f"收到: {user} → {text[:100]} (req_id={req_id[:8]}...)")

        # v2: 异步处理 + 带对话历史
        def _do_reply():
            with self.reply_lock:
                reply = self._call_claude(text)
                if reply and self.connected:
                    log(f"回复: {reply[:100]}")
                    self._reply_text(reply, body, req_id)
        threading.Thread(target=_do_reply, daemon=True).start()

    def _call_claude(self, msg):
        # 构建带历史上下文的 prompt
        context = ""
        if self.history:
            recent = self.history[-6:]  # 最近6轮
            context = "\n".join(recent) + "\n---\n"

        prompt = f"{SYS_PROMPT}\n\n{context}用户消息：{msg}"
        log(f"调用 claude CLI... (history: {len(self.history)}条)")
        try:
            result = subprocess.run(
                ["C:/Users/lenovo/.local/bin/claude", "-p", prompt, "--dangerously-skip-permissions"],
                capture_output=True, timeout=CLAUDE_TIMEOUT,
                env={**os.environ, "NO_COLOR": "1"}
            )
            if result.stdout:
                out = result.stdout.decode("utf-8", errors="replace").strip()
                if out:
                    log(f"Claude 返回 {len(out)} 字符")
                    # 缓存对话
                    self.history.append(f"用户: {msg}")
                    self.history.append(f"总管: {out[:300]}")
                    if len(self.history) > self.max_history:
                        self.history = self.history[-self.max_history:]
                    return out
            if result.stderr:
                err = result.stderr.decode("utf-8", errors="replace")
                log(f"Claude stderr: {err[:200]}")
            log(f"Claude 无输出, rc={result.returncode}")
            return "Claude 没有返回内容"
        except subprocess.TimeoutExpired:
            log("Claude 超时")
            return "处理超时，请稍后再试"
        except Exception as e:
            log(f"Claude 异常: {e}")
            return f"出错：{e}"

    def _reply_text(self, text, body, req_id):
        sid = uuid.uuid4().hex[:16]
        try:
            self.ws.send(json.dumps({
                "cmd": "aibot_respond_msg",
                "headers": {"req_id": req_id},
                "body": {"msgtype": "stream", "stream": {"id": sid, "finish": True, "content": text}},
            }))
        except Exception as e:
            log(f"发送回复失败: {e}")

if __name__ == "__main__":
    log("=== 总管 Claude Code 桥接器 v2 启动 ===")
    bridge = SupervisorBridge()
    try:
        bridge.run()
    except KeyboardInterrupt:
        log("=== 停止 ===")
        bridge.stop_event.set()
