# -*- coding: utf-8 -*-
"""
私人家管666 — 配置注入脚本
从 config/.env 读取 API 密钥，注入到各实例的 config.json 中
"""

import os
import json
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def load_env():
    """读取 .env 文件到字典"""
    env = {}
    env_path = os.path.join(BASE_DIR, "config", ".env")
    if not os.path.exists(env_path):
        print(f"❌ 找不到 {env_path}")
        print("请先复制 config/.env 并填入你的 API 密钥")
        sys.exit(1)

    with open(env_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip()
            value = value.strip()
            if value:
                env[key] = value
    return env

def inject_config(env):
    """将密钥注入各实例配置"""
    instances = {
        "task": os.path.join(BASE_DIR, "instances", "task", "config.json"),
        "emotion": os.path.join(BASE_DIR, "instances", "emotion", "config.json"),
        "fitness": os.path.join(BASE_DIR, "instances", "fitness", "config.json"),
        "notify": os.path.join(BASE_DIR, "instances", "notify", "config.json"),
    }

    # 密钥映射: 占位符 -> env 变量名
    placeholders = {
        "DEEPSEEK_API_KEY_PLACEHOLDER": "DEEPSEEK_API_KEY",
        "ARK_API_KEY_PLACEHOLDER": "ARK_API_KEY",
        "DASHSCOPE_API_KEY_PLACEHOLDER": "DASHSCOPE_API_KEY",
        "WEB_PASSWORD_PLACEHOLDER": "WEB_PASSWORD",
    }

    for name, path in instances.items():
        if not os.path.exists(path):
            print(f"⚠️  跳过 {name}: 找不到 {path}")
            continue

        with open(path, "r", encoding="utf-8") as f:
            config = json.load(f)

        modified = False
        for placeholder, env_key in placeholders.items():
            # 遍历 config 中所有值
            for key in config:
                if isinstance(config[key], str) and config[key] == placeholder:
                    if env_key in env and env[env_key]:
                        config[key] = env[env_key]
                        modified = True
                        print(f"  ✅ {name}: {key} 已注入")
                    else:
                        print(f"  ⚠️  {name}: {key} 未配置 ({env_key} 为空)")

        if modified:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            print(f"  💾 {name}/config.json 已保存")
        else:
            print(f"  ℹ️  {name}: 无需更新")

    # 同时写入 .env 格式文件到 instances 目录供 CowAgent 读取
    env_path = os.path.join(BASE_DIR, "config", ".env")
    for name in instances:
        dest = os.path.join(BASE_DIR, "instances", name, ".env")
        # 复制 env 内容
        env_content = ""
        if os.path.exists(env_path):
            with open(env_path, "r", encoding="utf-8") as f:
                env_content = f.read()
        with open(dest, "w", encoding="utf-8") as f:
            f.write(env_content)
        print(f"  📋 {name}/.env 已复制")

    print("\n✅ 配置注入完成！")

if __name__ == "__main__":
    env = load_env()
    inject_config(env)
