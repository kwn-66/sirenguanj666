#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""监控四个实例的日志，查看最近 API 调用错误"""
import os, time, glob

BASE = r"E:\sirenguanj666\instances"
NAMES = ["task", "emotion", "fitness", "notify"]

# 获取每个实例 log 文件的初始大小
sizes = {}
for name in NAMES:
    log = os.path.join(BASE, name, "run.log")
    sizes[name] = os.path.getsize(log) if os.path.exists(log) else 0

print("监控中... 去手机企业微信发消息测试")
print("Ctrl+C 停止")
print()

while True:
    for name in NAMES:
        log = os.path.join(BASE, name, "run.log")
        if not os.path.exists(log):
            continue
        new_size = os.path.getsize(log)
        if new_size > sizes[name]:
            with open(log, "r", encoding="utf-8") as f:
                f.seek(sizes[name])
                new = f.read()
            sizes[name] = new_size
            # 只看错误和关键信息
            for line in new.split("\n"):
                if any(kw in line for kw in ["ERROR", "error", "timeout", "Subscribe", "Failed", "exception", "proxy", "LLM", "Sending"]):
                    print(f"[{name}] {line.strip()[:150]}")
    time.sleep(2)
