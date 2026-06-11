# -*- coding: utf-8 -*-
"""私人管家666 启动器 — 代理 + 独立记忆"""

import os, sys

CWD = os.path.dirname(os.path.abspath(__file__))
INSTANCE = os.path.basename(CWD)
WORKSPACE = f"E:/sirenguanj666/data/workspace/{INSTANCE}"

# ═════ 代理配置 (如果cc-switch未运行,请注释掉下面的代理设置) ═════
# PROXY = "http://127.0.0.1:7896"
USE_PROXY = False  # 设置为 True 启用代理, False 禁用代理

if USE_PROXY:
    PROXY = "http://127.0.0.1:7896"
    for k in ("HTTP_PROXY","HTTPS_PROXY","http_proxy","https_proxy","ALL_PROXY","all_proxy"):
        os.environ[k] = PROXY
else:
    # 清除所有代理环境变量
    for k in ("HTTP_PROXY","HTTPS_PROXY","http_proxy","https_proxy","ALL_PROXY","all_proxy"):
        os.environ.pop(k, None)

# ═════ 先加 sys.path ═════
sys.path.insert(0, os.path.join(CWD, "CowAgent"))

# ═════ 1. 代理补丁 (仅在启用代理时应用) ═══════════════════════════════════════
if USE_PROXY:
    import requests

    _session_request = requests.Session.request
    def _patched_session_request(self, method, url, *args, **kwargs):
        if "proxies" not in kwargs:
            kwargs["proxies"] = {"http": PROXY, "https": PROXY}
        return _session_request(self, method, url, *args, **kwargs)
    requests.Session.request = _patched_session_request

    _get = requests.get
    def _patched_get(url, *args, **kwargs):
        if "proxies" not in kwargs:
            kwargs["proxies"] = {"http": PROXY, "https": PROXY}
        return _get(url, *args, **kwargs)
    requests.get = _patched_get

    _post = requests.post
    def _patched_post(url, *args, **kwargs):
        if "proxies" not in kwargs:
            kwargs["proxies"] = {"http": PROXY, "https": PROXY}
        return _post(url, *args, **kwargs)
    requests.post = _patched_post

# ═════ 2. 记忆隔离 ═══════════════════════════════════
def _get_ws():
    cwd = os.getcwd()
    return f"E:/sirenguanj666/data/workspace/{os.path.basename(cwd)}"

import agent.memory.config as amc
amc._default_workspace = _get_ws

_old_gdmc = amc.get_default_memory_config
def _new_gdmc():
    c = amc.MemoryConfig(workspace_root=_get_ws())
    amc._global_memory_config = c
    return c
amc.get_default_memory_config = _new_gdmc

from common.utils import expand_path as _orig_expand
import common.utils as cu
def _patched_expand(p):
    if p in ("~/cow", "~/.cow") or p.endswith("/cow"):
        return _get_ws()
    return _orig_expand(p)
cu.expand_path = _patched_expand

# ═════ 3. 启动 ═══════════════════════════════════════
os.makedirs(WORKSPACE, exist_ok=True)
os.chdir(CWD)
from app import run
run()
