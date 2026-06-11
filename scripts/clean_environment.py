# -*- coding: utf-8 -*-
"""
私人家管666 - 环境清理和修复脚本
用于清理智能体自动操作导致的网络问题和配置错误
"""

import os
import sys
import subprocess
import shutil

def run_command(cmd, description):
    """执行命令并显示结果"""
    print(f"\n{'='*60}")
    print(f"执行: {description}")
    print(f"命令: {cmd}")
    print('='*60)
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding='utf-8', errors='ignore')
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print("错误输出:", result.stderr)
        print(f"返回码: {result.returncode}")
        return result.returncode == 0
    except Exception as e:
        print(f"执行失败: {e}")
        return False

def clean_git():
    """清理Git状态"""
    print("\n🔄 步骤1: 清理Git状态")
    run_command("git reset --hard HEAD", "重置Git到HEAD")
    run_command("git clean -fd", "删除未跟踪文件")
    run_command("git status", "检查Git状态")

def clean_proxy():
    """清理代理设置"""
    print("\n🌐 步骤2: 清理代理设置")
    run_command("netsh winhttp reset proxy", "重置Windows HTTP代理")
    
    # 清除环境变量
    for var in ["HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy"]:
        os.environ.pop(var, None)
        print(f"已清除环境变量: {var}")
    
    # 清除Git代理
    run_command("git config --global --unset http.proxy", "清除Git HTTP代理")
    run_command("git config --global --unset https.proxy", "清除Git HTTPS代理")

def reset_network():
    """重置网络设置"""
    print("\n🔧 步骤3: 重置网络设置")
    run_command("ipconfig /flushdns", "刷新DNS缓存")
    run_command("netsh winsock reset", "重置Winsock")
    run_command("netsh int ip reset", "重置TCP/IP栈")

def clean_python_cache():
    """清理Python缓存"""
    print("\n🐍 步骤4: 清理Python缓存")
    
    # 删除__pycache__目录
    for root, dirs, files in os.walk('.'):
        for dir_name in dirs:
            if dir_name == '__pycache__':
                path = os.path.join(root, dir_name)
                try:
                    shutil.rmtree(path)
                    print(f"已删除: {path}")
                except Exception as e:
                    print(f"删除失败 {path}: {e}")
        
        # 删除.pyc文件
        for file_name in files:
            if file_name.endswith('.pyc'):
                path = os.path.join(root, file_name)
                try:
                    os.remove(path)
                    print(f"已删除: {path}")
                except Exception as e:
                    print(f"删除失败 {path}: {e}")

def check_claude_config():
    """检查Claude配置"""
    print("\n🤖 步骤5: 检查Claude配置")
    claude_settings = ".claude/settings.json"
    if os.path.exists(claude_settings):
        print(f"✓ Claude配置文件存在: {claude_settings}")
        with open(claude_settings, 'r', encoding='utf-8') as f:
            content = f.read()
            print("配置内容:")
            print(content)
    else:
        print(f"✗ Claude配置文件不存在: {claude_settings}")

def check_api_config():
    """检查API配置"""
    print("\n🔑 步骤6: 检查API配置")
    env_file = "config/.env"
    if os.path.exists(env_file):
        print(f"✓ API配置文件存在: {env_file}")
        with open(env_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                if not line.startswith('#') and '=' in line:
                    key = line.split('=')[0].strip()
                    value = line.split('=')[1].strip()
                    if value and not value.startswith('在此填入'):
                        print(f"  ✓ {key}: 已配置")
                    else:
                        print(f"  ⚠ {key}: 未配置或为占位符")
    else:
        print(f"✗ API配置文件不存在: {env_file}")

def main():
    print("="*60)
    print("私人家管666 - 环境清理和修复工具")
    print("="*60)
    print("\n此脚本将:")
    print("1. 清理Git状态")
    print("2. 清理代理设置")
    print("3. 重置网络设置")
    print("4. 清理Python缓存")
    print("5. 检查Claude配置")
    print("6. 检查API配置")
    print("\n⚠️  注意: 某些网络重置操作可能需要重启计算机才能生效")
    print("="*60)
    
    confirm = input("\n是否继续? (y/n): ")
    if confirm.lower().lower() != 'y':
        print("已取消")
        return
    
    # 切换到项目根目录
    project_root = os.path.dirname(os.path.abspath(__file__))
    os.chdir(project_root)
    print(f"\n工作目录: {project_root}")
    
    # 执行清理步骤
    clean_git()
    clean_proxy()
    reset_network()
    clean_python_cache()
    check_claude_config()
    check_api_config()
    
    print("\n" + "="*60)
    print("✅ 清理完成!")
    print("="*60)
    print("\n后续步骤:")
    print("1. 如果使用cc-switch代理,请确保代理服务正在运行")
    print("2. 如需启用代理,修改proxy_launcher.py中的 USE_PROXY = True")
    print("3. 建议重启计算机以确保网络设置完全生效")
    print("4. 检查DeepSeek API密钥是否正确配置在 config/.env 文件中")
    print("="*60)

if __name__ == "__main__":
    main()


