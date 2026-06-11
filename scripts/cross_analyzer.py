# -*- coding: utf-8 -*-
"""
私人家管666 — 跨窗口联动分析引擎
定时读取所有 Agent 的数据库，做关联分析，生成用户状态摘要。

运行方式: python scripts/cross_analyzer.py（独立的定时任务）
"""

import sqlite3
import json
import os
from datetime import datetime, timedelta

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED_STATE_PATH = os.path.join(BASE_DIR, "data", "cross_state.json")


def load_db(db_path: str, query: str, params=()):
    """安全读取 SQLite 数据库"""
    if not os.path.exists(db_path):
        return []
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(query, params)
        rows = [dict(r) for r in cur.fetchall()]
        conn.close()
        return rows
    except Exception as e:
        print(f"  ⚠️ 读取数据库失败 {db_path}: {e}")
        return []


def analyze_emotion(db_dir: str) -> dict:
    """分析情感顾问的数据库"""
    db_path = os.path.join(db_dir, "emotion", "conversations.db")
    recent = load_db(db_path,
        "SELECT role, content, created_at FROM conversations "
        "WHERE created_at > ? ORDER BY created_at DESC LIMIT 50",
        ((datetime.now() - timedelta(days=7)).isoformat(),))

    mood_scores = []
    for row in recent:
        if row["role"] == "user":
            content = row["content"].lower()
            # 简单情绪关键词检测
            positive = any(w in content for w in ["开心", "高兴", "不错", "很棒", "好多了", "谢谢"])
            negative = any(w in content for w in ["难过", "焦虑", "烦", "累", "压力", "不开心", "生气", "崩溃"])
            if positive and not negative:
                mood_scores.append(7)
            elif negative and not positive:
                mood_scores.append(3)
            elif positive and negative:
                mood_scores.append(5)

    avg_mood = sum(mood_scores) / len(mood_scores) if mood_scores else None
    return {
        "recent_messages": len(recent),
        "avg_mood_7d": round(avg_mood, 1) if avg_mood else "无数据",
        "mood_trend": "上升" if avg_mood and avg_mood > 5 else ("下降" if avg_mood and avg_mood < 4 else "平稳"),
    }


def analyze_fitness(db_dir: str) -> dict:
    """分析健身教练的数据库"""
    db_path = os.path.join(db_dir, "fitness", "conversations.db")
    recent = load_db(db_path,
        "SELECT role, content, created_at FROM conversations "
        "WHERE created_at > ? ORDER BY created_at DESC LIMIT 100",
        ((datetime.now() - timedelta(days=7)).isoformat(),))

    training_days = set()
    for row in recent:
        if row["role"] == "user":
            content = row["content"]
            if any(w in content for w in ["训练", "深蹲", "卧推", "硬拉", "跑步", "组", "kg"]):
                date = row["created_at"][:10] if row["created_at"] else ""
                if date:
                    training_days.add(date)

    return {
        "training_days_7d": len(training_days),
        "training_consistency": "优秀" if len(training_days) >= 5 else (
            "良好" if len(training_days) >= 3 else "需要加油"),
    }


def analyze_tasks(db_dir: str) -> dict:
    """分析任务助手的数据库"""
    db_path = os.path.join(db_dir, "task", "conversations.db")
    recent = load_db(db_path,
        "SELECT role, content, created_at FROM conversations "
        "WHERE created_at > ? ORDER BY created_at DESC LIMIT 50",
        ((datetime.now() - timedelta(days=3)).isoformat(),))

    task_count = sum(1 for r in recent if r["role"] == "user")
    return {
        "recent_requests": task_count,
        "workload": "高" if task_count > 20 else ("中" if task_count > 10 else "低"),
    }


def generate_state(analyses: dict) -> dict:
    """综合各窗口分析，生成跨窗口建议"""
    state = {
        "last_analysis": datetime.now().isoformat(),
        "emotion": analyses.get("emotion", {}),
        "fitness": analyses.get("fitness", {}),
        "tasks": analyses.get("tasks", {}),
        "recommendations": [],
    }

    # 联动规则
    emotion = analyses.get("emotion", {})
    fitness = analyses.get("fitness", {})
    tasks = analyses.get("tasks", {})

    # 情绪低 + 训练少 = 建议减量
    if emotion.get("mood_trend") == "下降" and fitness.get("training_days_7d", 0) < 3:
        state["recommendations"].append("用户情绪下降且训练减少，建议健身教练降低强度，情感顾问增加回访频率")

    # 工作量大 + 情绪低 = 减压优先
    if tasks.get("workload") in ("高", "中") and emotion.get("mood_trend") == "下降":
        state["recommendations"].append("用户近期工作量大且情绪下降，建议减少信息推送，关注压力管理")

    # 训练规律 + 情绪好 = 继续保持
    if fitness.get("training_consistency") in ("优秀", "良好") and emotion.get("mood_trend") == "上升":
        state["recommendations"].append("用户状态良好，可以适当提高训练强度或增加新挑战")

    return state


def main():
    db_dir = os.path.join(BASE_DIR, "data", "db")
    os.makedirs(os.path.dirname(SHARED_STATE_PATH), exist_ok=True)

    print("=" * 50)
    print("  跨窗口联动分析引擎")
    print(f"  运行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)

    analyses = {}

    print("\n📊 情感分析...")
    analyses["emotion"] = analyze_emotion(db_dir)

    print("💪 健身分析...")
    analyses["fitness"] = analyze_fitness(db_dir)

    print("🤖 任务分析...")
    analyses["tasks"] = analyze_tasks(db_dir)

    state = generate_state(analyses)

    with open(SHARED_STATE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)

    print(f"\n📝 分析摘要:")
    print(f"   情绪趋势: {analyses['emotion'].get('mood_trend', 'N/A')}")
    print(f"   7天训练: {analyses['fitness'].get('training_days_7d', 'N/A')} 天")
    print(f"   工作负荷: {analyses['tasks'].get('workload', 'N/A')}")

    if state["recommendations"]:
        print(f"\n🔗 跨窗口建议:")
        for r in state["recommendations"]:
            print(f"   → {r}")

    print(f"\n💾 状态已保存到 {SHARED_STATE_PATH}")
    print("=" * 50)


if __name__ == "__main__":
    main()
