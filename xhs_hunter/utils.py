"""工具函数"""
import re
import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple


def format_number(n: int) -> str:
    """格式化数字：1.2万、3.4k等"""
    if n >= 10000:
        return f"{n/10000:.1f}万"
    elif n >= 1000:
        return f"{n/1000:.1f}k"
    return str(n)


def parse_number(s: str) -> int:
    """解析中文数字字符串：1.2万 -> 12000, 3.4k -> 3400"""
    s = s.strip().lower()
    if "万" in s:
        return int(float(s.replace("万", "")) * 10000)
    elif "w" in s:
        return int(float(s.replace("w", "")) * 10000)
    elif "k" in s:
        return int(float(s.replace("k", "")) * 1000)
    try:
        return int(re.sub(r"[^\d]", "", s))
    except ValueError:
        return 0


def extract_keywords(text: str) -> List[str]:
    """从文本中提取关键词（简单实现：提取2-4字中文词组）"""
    # 移除标点和特殊字符
    clean = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9]", " ", text)
    words = clean.split()
    # 过滤长度
    keywords = [w for w in words if 2 <= len(w) <= 8]
    # 去重并保持顺序
    seen = set()
    result = []
    for w in keywords:
        if w not in seen:
            seen.add(w)
            result.append(w)
    return result[:10]


def extract_hashtags(text: str) -> List[str]:
    """提取#标签"""
    return re.findall(r"#([^#\s]+)", text)


def calc_engagement_rate(likes: int, comments: int, collects: int,
                          shares: int, followers: int) -> float:
    """计算互动率"""
    if followers == 0:
        return 0.0
    total_interactions = likes + comments * 4 + collects + shares * 4
    return round(total_interactions / followers * 100, 2)


def is_hot_note(likes: int, comments: int, collects: int,
                 avg_likes: float, threshold: float = 2.0) -> bool:
    """判断是否爆款笔记（点赞超过平均值的threshold倍）"""
    if avg_likes == 0:
        return likes > 1000
    return likes >= avg_likes * threshold


def generate_posting_schedule(days: int = 30, posts_per_week: int = 3,
                                best_times: List[str] = None) -> List[Dict]:
    """生成发布时间表"""
    if best_times is None:
        best_times = ["12:00", "18:00", "21:00"]
    schedule = []
    start = datetime.now()
    # 选择发布日（每周一、三、五或二、四、六）
    post_days = []
    for i in range(days):
        d = start + timedelta(days=i)
        if d.weekday() in [0, 2, 4]:  # 周一、三、五
            post_days.append(d)
        if len(post_days) >= posts_per_week * (days // 7 + 1):
            break

    for i, d in enumerate(post_days[:days]):
        time_slot = best_times[i % len(best_times)]
        schedule.append({
            "date": d.strftime("%Y-%m-%d"),
            "time": time_slot,
            "datetime": f"{d.strftime('%Y-%m-%d')} {time_slot}",
            "weekday": ["周一", "周二", "周三", "周四", "周五", "周六", "周日"][d.weekday()],
        })
    return schedule


def slugify(text: str) -> str:
    """生成文件名友好的slug"""
    # 移除特殊字符，保留中文、英文、数字、下划线
    slug = re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9_-]", "_", text)
    slug = re.sub(r"_+", "_", slug).strip("_")
    return slug[:50] or "untitled"


def random_id(length: int = 8) -> str:
    """生成随机ID"""
    chars = "abcdefghijklmnopqrstuvwxyz0123456789"
    return "".join(random.choice(chars) for _ in range(length))
