# 私人家管666 - Claude环境恢复指南

## 问题描述
智能体自动上传项目到GitHub时,由于网络问题导致:
- Claude插件和终端无法连接API (ConnectionRefused错误)
- cc-switch代理连接失败
- 系统网络设置被修改

## 已执行的清理操作

### 1. Git状态清理
```bash
git reset --hard HEAD      # 重置所有本地修改
git clean -fd              # 删除未跟踪的文件
```

### 2. 代理设置清理
- ✅ 重置Windows HTTP代理: `netsh winhttp reset proxy`
- ✅ 清除环境变量: HTTP_PROXY, HTTPS_PROXY等
- ✅ 清除Git全局代理配置

### 3. 网络设置重置
```bash
ipconfig /flushdns         # 刷新DNS缓存
netsh winsock reset        # 重置Winsock
netsh int ip reset         # 重置TCP/IP栈
```

### 4. Python缓存清理
- ✅ 删除所有 `__pycache__` 目录
- ✅ 删除所有 `.pyc` 文件

### 5. 项目配置修复
已修改以下文件,添加代理开关控制:
- `proxy_launcher.py`
- `instances/task/proxy_launcher.py`
- `instances/emotion/proxy_launcher.py`
- `instances/fitness/proxy_launcher.py`
- `instances/notify/proxy_launcher.py`
- `instances/supervisor/proxy_launcher.py`

**修改内容:**
```python
USE_PROXY = False  # 默认禁用代理,需要时改为True
```

## 恢复Claude正常使用的步骤

### 步骤1: 确认cc-switch状态

如果你使用cc-switch挂DeepSeek API:

1. **检查cc-switch是否运行**
   - 打开cc-switch应用
   - 确认代理服务正在运行
   - 记录代理端口(默认通常是7896)

2. **如果需要启用代理**
   - 编辑 `proxy_launcher.py` 和所有instances下的proxy_launcher.py
   - 将 `USE_PROXY = False` 改为 `USE_PROXY = True`
   - 确认 `PROXY = "http://127.0.0.1:7896"` 中的端口与cc-switch一致

### 步骤2: 配置API密钥

编辑 `config/.env` 文件:

```env
# 填入你的DeepSeek API密钥
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx

# 如果使用代理,确保cc-switch正在运行
# 如果不使用代理,设置为直连
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
```

### 步骤3: 重启服务

1. **重启VSCode**
   - 完全关闭VSCode
   - 重新打开项目

2. **重启Claude插件**
   - 在VSCode中禁用Claude扩展
   - 重新启用Claude扩展

3. **测试连接**
   ```bash
   python scripts\check_network_status.py
   ```

### 步骤4: 验证修复

在Claude插件或终端中执行简单命令:

```
你好,请回复"测试成功"
```

如果收到正常回复,说明环境已恢复。

## 常见问题

### Q1: 仍然显示 ConnectionRefused 错误?

**解决方案:**
1. 确认cc-switch正在运行
2. 检查代理端口是否正确
3. 尝试暂时禁用代理(`USE_PROXY = False`)直接连接
4. 重启计算机

### Q2: API检查仍然失败?

**解决方案:**
1. 检查 `config/.env` 中的API密钥是否正确
2. 确认DeepSeek账户余额充足
3. 检查网络连接是否正常
4. 运行 `python scripts\check_network_status.py` 查看详细诊断

### Q3: 如何完全禁用代理?

**解决方案:**
1. 在所有 `proxy_launcher.py` 文件中设置 `USE_PROXY = False`
2. 运行清理脚本:
   ```bash
   python scripts\clean_environment.py
   ```
3. 重启所有服务

## 预防建议

1. **限制智能体的自动操作权限**
   - 在 `.claude/settings.json` 中限制允许的命令
   - 避免授予git push等高风险操作权限

2. **定期备份配置**
   - 备份 `config/.env` 文件
   - 备份重要的工作区数据

3. **监控网络状态**
   - 定期检查代理状态
   - 使用 `scripts/check_network_status.py` 进行诊断

## 工具脚本

项目提供了两个实用脚本:

1. **clean_environment.py** - 环境清理工具
   ```bash
   python scripts\clean_environment.py
   ```

2. **check_network_status.py** - 网络状态检查
   ```bash
   python scripts\check_network_status.py
   ```

## 联系支持

如果问题仍未解决,请提供以下信息:
1. `python scripts\check_network_status.py` 的输出
2. cc-switch的运行状态截图
3. Claude插件的错误日志
