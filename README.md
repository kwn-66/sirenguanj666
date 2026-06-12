# 私人家管666 — AI 智能体团队

基于 [CowAgent](https://github.com/cowagent/cowagent) 构建的本地多智能体系统，通过企业微信连接用户，每个智能体负责不同领域。

## 智能体

| 智能体 | 角色 | 模型 | 能力 |
|--------|------|------|------|
| 🤖 任务助手 | 首席执行助理 | DeepSeek V4 | 代码、文件、截图、桌面操控、信息整理 |
| 💝 情感顾问 | 心理成长顾问 | DeepSeek V4 | 倾听、共情、情绪追踪、CBT 方法 |
| 💪 健身教练 | 训练营养顾问 | DeepSeek V4 | 训练记录、饮食追踪、身体数据分析 |
| 📢 推送助手 | 信息中枢 | DeepSeek V4 | 天气、新闻、AI 论文、定时推送 |
| 🧠 总管 | 协调者 | Claude Code | 任务拆解、联网搜索、多 Agent 协调 |

## 项目结构

```
sirenguanj666/
├── CowAgent/              # 核心引擎（基于开源 CowAgent）
├── instances/             # 智能体实例
│   ├── task/              # 任务助手 (端口 9899)
│   ├── emotion/           # 情感顾问 (端口 9898)
│   ├── fitness/           # 健身教练 (端口 9897)
│   ├── notify/            # 推送助手 (端口 9896)
│   └── supervisor/        # 总管桥接器 (Claude Code)
├── manager/               # 管理控制台 (端口 9895, 纯标准库)
│   ├── app.py             # HTTP API + 进程管理
│   └── templates/         # Web 界面
├── config/                # 全局配置 (.env 模板)
├── scripts/               # 启动/停止/配置脚本
├── prompts/               # 系统提示词
├── data/                  # 运行时数据（自动生成）
└── extensions/            # 扩展插件
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r CowAgent/requirements.txt
pip install websocket-client psutil flask
```

### 2. 配置 API 密钥

编辑 `config/.env`，填入：
- `DEEPSEEK_API_KEY` — DeepSeek API 密钥（必填）
- `ZHIPU_API_KEY` — 智谱 API 密钥（搜索功能）
- `QWEATHER_API_KEY` — 和风天气 API 密钥（天气推送）

### 3. 创建企业微信机器人

在 [work.weixin.qq.com](https://work.weixin.qq.com) 创建 4-5 个机器人，获取 Bot ID 和 Secret。

编辑 `instances/{name}/config.json`，填入对应的 `wecom_bot_id` 和 `wecom_bot_secret`。

### 4. 注入配置

```bash
python scripts/inject_config.py
```

### 5. 启动

```bash
# 启动所有智能体
scripts/start_all.bat

# 启动管理控制台（单独）
python manager/app.py
```

管理控制台：http://127.0.0.1:9895（密码：666）

### 6. 配置自启动

```bash
# 以管理员权限运行
powershell -ExecutionPolicy Bypass -File scripts/setup_wakeup.ps1
```

## 管理控制台功能

- 🟢 实时监控 5 个智能体状态（CPU、内存、运行时长）
- ▶️ 单独启动/停止任意智能体
- 📋 实时日志查看（支持错误高亮）
- 📱 手机浏览器可访问（局域网内）
- 🔐 密码保护

## 桌面操控

任务助手内置 `desktop-control` skill，支持：
- 启动应用、切换窗口
- 发送按键、自动输入
- 截图、列出活动窗口
- 纯 Python 标准库，零额外依赖

## 技术栈

- **AI 模型**：DeepSeek V4 Pro, Claude Code
- **通道**：企业微信 WebSocket API
- **Web 管理台**：Python 标准库 http.server + 纯 JS
- **存储**：SQLite（运行时数据）
- **代理**：HTTP 代理（127.0.0.1:7896，DeepSeek API 需要）

## 注意事项与已知限制

### 🔗 底层记忆隔离

各智能体实例共享同一套底层记忆存储机制（基于 SQLite），在极端场景下可能出现上下文交叉污染。尽管每个实例在逻辑上独立运行，但底层的对话历史与长期记忆存储并未做完全隔离，多实例高频交互时存在信息串扰风险。

### 💰 Token 消耗

多智能体并发运行会产生显著的 Token 消耗。对于日常使用频次较高的用户，建议留意 Token 使用量——同时运行 4-5 个智能体实例的月均消耗可能远超单 Agent 场景，对于非高频使用场景或 API 预算有限的用户，建议按需启动而非全量运行。

### 📱 移动端远程控制延迟

总管模块通过 Web 管理控制台（端口 9895）提供移动端远程操控能力。但在手机浏览器访问时，受限于网络环境与 WebSocket 连接稳定性，可能出现以下情况：
- 页面响应速度显著低于桌面端
- 操作指令发出后等待时间延长
- 极端情况下提示"响应时间过长，请重新尝试"

建议在移动端远程使用时保持网络稳定，并避免在弱网环境下执行耗时操作。

## 许可证

基于 CowAgent 开源项目（MIT License）。
本项目的自定义部分同样以 MIT License 发布。
