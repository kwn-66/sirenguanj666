#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""修复所有实例的 config.json，统一加 proxy 和独立 workspace"""

import json
import os

BASE = r"E:\sirenguanj666\instances"
NAMES = ["task", "emotion", "fitness", "notify"]

for name in NAMES:
    dir_path = os.path.join(BASE, name)

    # 修复根目录 config.json (app启动时从CWD读取的)
    root_cfg = os.path.join(dir_path, "config.json")
    if os.path.exists(root_cfg):
        try:
            with open(root_cfg, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        except:
            cfg = {}
        cfg["proxy"] = "http://127.0.0.1:7896"
        cfg["agent_workspace"] = f"E:/sirenguanj666/data/workspace/{name}"
        with open(root_cfg, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)

    # 同样修复 CowAgent 子目录下的 config.json
    cow_cfg = os.path.join(dir_path, "CowAgent", "config.json")
    if os.path.exists(cow_cfg):
        try:
            with open(cow_cfg, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        except:
            cfg = {}
        cfg["proxy"] = "http://127.0.0.1:7896"
        cfg["agent_workspace"] = f"E:/sirenguanj666/data/workspace/{name}"
        with open(cow_cfg, "w", encoding="utf-8", newline="\n") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)

    print(f"{name}: OK")

print("Done.")
