# -*- coding: utf-8 -*-
"""给四个Agent注入智谱搜索API Key"""
import json

KEY = "ca82b9788d04418cb6164c24746af9c8.cRJqlEOcRhJvEo1n"
INSTANCES = ["task", "emotion", "fitness", "notify"]

for name in INSTANCES:
    paths = [
        f"E:/sirenguanj666/instances/{name}/config.json",
        f"E:/sirenguanj666/instances/{name}/CowAgent/config.json",
    ]
    for p in paths:
        try:
            with open(p, "r", encoding="utf-8") as f:
                cfg = json.load(f)
            cfg["zhipu_ai_api_key"] = KEY
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
            print(f"OK: {p}")
        except FileNotFoundError:
            print(f"SKIP (not found): {p}")
        except Exception as e:
            print(f"FAIL: {p} - {e}")
print("Done.")
