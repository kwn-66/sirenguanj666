# -*- coding: utf-8 -*-
"""
检查当前系统的网络和代理状态
"""

import os
import subprocess
import json

def check_system_proxy():
    """检查系统代理设置"""
    print("="*60)
    print("系统代理设置检查")
    print("="*60)
    
    # 检查环境变量
    proxy_vars = ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"]
    print("\n环境变量:")
    for var in proxy_vars:
        value = os.environ.get(var, "")
        if value:
            print(f"  {var} = {value}")
        else:
            print(f"  {var} = (未设置)")
    
    # 检查Windows HTTP代理
    print("\nWindows HTTP代理:")
    try:
        result = subprocess.run("netsh winhttp show proxy", shell=True, capture_output=True, text=True, encoding='gbk')
        print(result.stdout)
    except Exception as e:
        print(f"检查失败: {e}")

def check_git_config():
    """检查Git配置"""
    print("\n" + "="*60)
    print("Git配置检查")
    print("="*60)
    
    configs = [
        ("git config --global http.proxy", "全局HTTP代理"),
        ("git config --global https.proxy", "全局HTTPS代理"),
        ("git config --local http.proxy", "本地HTTP代理"),
        ("git config --local https.proxy", "本地HTTPS代理"),
    ]
    
    for cmd, desc in configs:
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8')
            value = result.stdout.strip()
            if value:
                print(f"  {desc}: {value}")
            else:
                print(f"  {desc}: (未设置)")
        except Exception as e:
            print(f"  {desc}: 检查失败 - {e}")

def check_claude_status():
    """检查Claude状态"""
    print("\n" + "="*60)
    print("Claude配置检查")
    print("="*60)
    
    claude_settings = ".claude/settings.json"
    if os.path.exists(claude_settings):
        print(f"\n✓ Claude配置文件存在: {claude_settings}")
        try:
            with open(claude_settings, 'r', encoding='utf-8') as f:
                content = json.load(f)
                print(json.dumps(content, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"读取失败: {e}")
    else:
        print(f"\n✗ Claude配置文件不存在")

def check_api_connectivity():
    """检查API连接性"""
    print("\n" + "="*60)
    print("API连接测试")
    print("="*60)
    
    # 检查.env文件
    env_file = "config/.env"
    if os.path.exists(env_file):
        print(f"\nAPI配置文件: {env_file}")
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and 'DEEPSEEK' in line:
                    print(f"  {line}")
    else:
        print(f"\n✗ API配置文件不存在")
    
    # 尝试测试连接
    print("\n测试DeepSeek API连接...")
    try:
        import requests
        
        # 读取API密钥
        api_key = ""
        api_base = "https://api.deepseek.com/v1"
        
        if os.path.exists(env_file):
            with open(env_file, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.startswith('DEEPSEEK_API_KEY='):
                        api_key = line.split('=', 1)[1].strip()
                    elif line.startswith('DEEPSEEK_API_BASE='):
                        api_base = line.split('=', 1)[1].strip()
        
        if not api_key or api_key.startswith('在此填入'):
            print("  ⚠️  DeepSeek API密钥未配置")
            return
        
        # 测试连接
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        response = requests.get(
            f"{api_base}/models",
            headers=headers,
            timeout=10
        )
        
        if response.status_code == 200:
            print("  ✓ DeepSeek API连接成功!")
        else:
            print(f"  ✗ DeepSeek API连接失败: {response.status_code}")
            print(f"    响应: {response.text[:200]}")
            
    except Exception as e:
        print(f"  ✗ 连接测试失败: {e}")
        print(f"    提示: 如果使用代理,请确保cc-switch正在运行")

def main():
    print("\n" + "="*60)
    print("私人家管666 - 网络和代理状态检查")
    print("="*60 + "\n")
    
    check_system_proxy()
    check_git_config()
    check_claude_status()
    check_api_connectivity()
    
    print("\n" + "="*60)
    print("检查完成")
    print("="*60)
    print("\n建议:")
    print("1. 如果需要使用代理,确保cc-switch正在运行在正确端口")
    print("2. 如果不使用代理,确保所有代理设置为空")
    print("3. 重启VSCode和Claude插件以应用更改")
    print("="*60)

if __name__ == "__main__":
    main()
