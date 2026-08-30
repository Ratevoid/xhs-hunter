"""对标账号分析器"""
import re
from collections import Counter
from typing import List, Dict, Tuple
from .database import Database
from .models import Account, Note
from .utils import extract_keywords, calc_engagement_rate, is_hot_note, format_number


class AccountAnalyzer:
    """账号分析器：分析对标账号的内容模式、爆款规律、选题方向"""

    def __init__(self, db: Database):
        self.db = db

    def analyze_account(self, account_id: int) -> Dict:
        """深度分析单个账号"""
        account = self.db.get_account(account_id)
        if not account:
            return {"error": "账号不存在"}

        notes = self.db.list_notes(account_id=account_id, limit=200)
        hot_notes = self.db.get_hot_notes(account_id=account_id, limit=50)

        # 基础统计
        stats = self._calc_basic_stats(notes)

        # 爆款分析
        hot_analysis = self._analyze_hot_notes(hot_notes)

        # 选题模式
        topic_patterns = self._extract_topic_patterns(notes)

        # 标题模式
        title_patterns = self._analyze_title_patterns(notes)

        # 关键词云
        keywords = self._extract_top_keywords(notes, top_n=30)

        # 发布时间分析
        publish_pattern = self._analyze_publish_pattern(notes)

        return {
            "account": account,
            "basic_stats": stats,
            "hot_analysis": hot_analysis,
            "topic_patterns": topic_patterns,
            "title_patterns": title_patterns,
            "top_keywords": keywords,
            "publish_pattern": publish_pattern,
            "recommendations": self._generate_recommendations(account, stats, hot_analysis),
        }

    def _calc_basic_stats(self, notes: List[Dict]) -> Dict:
        """计算基础统计"""
        if not notes:
            return {"total_notes": 0}

        likes_list = [n["likes"] for n in notes]
        comments_list = [n["comments"] for n in notes]
        collects_list = [n["collects"] for n in notes]

        return {
            "total_notes": len(notes),
            "avg_likes": round(sum(likes_list) / len(likes_list), 1),
            "avg_comments": round(sum(comments_list) / len(comments_list), 1),
            "avg_collects": round(sum(collects_list) / len(collects_list), 1),
            "max_likes": max(likes_list),
            "max_comments": max(comments_list),
            "median_likes": sorted(likes_list)[len(likes_list) // 2],
            "hot_note_count": sum(1 for n in notes if n.get("is_hot")),
            "hot_rate": round(sum(1 for n in notes if n.get("is_hot")) / len(notes) * 100, 1),
        }

    def _analyze_hot_notes(self, hot_notes: List[Dict]) -> Dict:
        """分析爆款笔记的共同特征"""
        if not hot_notes:
            return {"count": 0, "message": "暂无爆款笔记数据"}

        # 爆款标题关键词
        title_words = []
        for n in hot_notes:
            title_words.extend(extract_keywords(n.get("title", "")))

        # 爆款类型分布
        type_counter = Counter(n.get("note_type", "image") for n in hot_notes)

        # 爆款标签
        all_tags = []
        for n in hot_notes:
            all_tags.extend(n.get("topic_tags", []))

        return {
            "count": len(hot_notes),
            "avg_likes": round(sum(n["likes"] for n in hot_notes) / len(hot_notes), 1),
            "top_title_keywords": Counter(title_words).most_common(15),
            "type_distribution": dict(type_counter),
            "top_tags": Counter(all_tags).most_common(15),
            "sample_titles": [n["title"] for n in hot_notes[:10]],
        }

    def _extract_topic_patterns(self, notes: List[Dict]) -> List[Dict]:
        """提取选题模式"""
        patterns = []

        # 按关键词聚类
        all_keywords = []
        for n in notes:
            kws = extract_keywords(n.get("title", ""))
            all_keywords.extend(kws)

        top_kws = Counter(all_keywords).most_common(20)

        for kw, count in top_kws[:10]:
            related_notes = [n for n in notes if kw in n.get("title", "")]
            if related_notes:
                avg_likes = sum(n["likes"] for n in related_notes) / len(related_notes)
                patterns.append({
                    "keyword": kw,
                    "note_count": len(related_notes),
                    "avg_likes": round(avg_likes, 1),
                    "sample_titles": [n["title"] for n in related_notes[:3]],
                })

        return sorted(patterns, key=lambda x: x["avg_likes"], reverse=True)

    def _analyze_title_patterns(self, notes: List[Dict]) -> Dict:
        """分析标题模式"""
        titles = [n.get("title", "") for n in notes if n.get("title")]

        patterns = {
            "数字型": 0,
            "提问型": 0,
            "痛点型": 0,
            "情绪型": 0,
            "对比型": 0,
            "教程型": 0,
            "清单型": 0,
        }

        for title in titles:
            if re.search(r"\d+", title):
                patterns["数字型"] += 1
            if re.search(r"[?？吗呢啊]", title):
                patterns["提问型"] += 1
            if re.search(r"别再|不要|避坑|踩雷|智商税", title):
                patterns["痛点型"] += 1
            if re.search(r"[😭😱🔥💯绝了谁懂]", title):
                patterns["情绪型"] += 1
            if re.search(r"vs|对比|前后|before", title, re.I):
                patterns["对比型"] += 1
            if re.search(r"教程|手把手|怎么|如何|步骤", title):
                patterns["教程型"] += 1
            if re.search(r"合集|清单|推荐|大全|必入", title):
                patterns["清单型"] += 1

        total = len(titles) if titles else 1
        return {
            "total_titles": len(titles),
            "patterns": {k: {"count": v, "rate": round(v / total * 100, 1)}
                        for k, v in patterns.items()},
            "avg_title_length": round(sum(len(t) for t in titles) / total, 1) if titles else 0,
        }

    def _extract_top_keywords(self, notes: List[Dict], top_n: int = 30) -> List[Tuple[str, int]]:
        """提取高频关键词"""
        all_words = []
        for n in notes:
            all_words.extend(extract_keywords(n.get("title", "")))
            all_words.extend(extract_keywords(n.get("content", "")[:200]))
        return Counter(all_words).most_common(top_n)

    def _analyze_publish_pattern(self, notes: List[Dict]) -> Dict:
        """分析发布时间模式"""
        if not notes:
            return {}

        hour_counter = Counter()
        weekday_counter = Counter()

        for n in notes:
            pub_time = n.get("publish_time", "")
            if pub_time:
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(pub_time.replace("Z", "+00:00"))
                    hour_counter[dt.hour] += 1
                    weekday_counter[dt.weekday()] += 1
                except (ValueError, TypeError):
                    pass

        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        return {
            "best_hours": [h for h, _ in hour_counter.most_common(3)],
            "best_weekdays": [weekdays[w] for w, _ in weekday_counter.most_common(3)],
            "hour_distribution": dict(sorted(hour_counter.items())),
            "weekday_distribution": {weekdays[w]: c for w, c in sorted(weekday_counter.items())},
        }

    def _generate_recommendations(self, account: Dict, stats: Dict,
                                    hot_analysis: Dict) -> List[str]:
        """生成模仿建议"""
        recs = []

        if stats.get("hot_rate", 0) > 20:
            recs.append(f"该账号爆款率{stats['hot_rate']}%，内容模式成熟，值得深度模仿")
        else:
            recs.append("该账号爆款率一般，建议参考其选题方向但优化内容质量")

        if hot_analysis.get("top_title_keywords"):
            top_kws = [kw for kw, _ in hot_analysis["top_title_keywords"][:5]]
            recs.append(f"爆款标题高频词：{'、'.join(top_kws)}，你的标题应包含类似关键词")

        if hot_analysis.get("type_distribution"):
            dominant_type = max(hot_analysis["type_distribution"].items(), key=lambda x: x[1])
            recs.append(f"该账号以{dominant_type[0]}内容为主，建议保持相同内容形式")

        recs.append(f"账号平均点赞{stats.get('avg_likes', 0)}，你的目标应先达到这个水平的60%")

        return recs

    def compare_accounts(self, account_ids: List[int]) -> Dict:
        """多账号对比分析"""
        results = []
        for aid in account_ids:
            analysis = self.analyze_account(aid)
            if "error" not in analysis:
                results.append(analysis)

        if not results:
            return {"error": "没有可对比的账号"}

        # 找出共同爆款关键词
        all_hot_kws = []
        for r in results:
            if r["hot_analysis"].get("top_title_keywords"):
                all_hot_kws.extend([kw for kw, _ in r["hot_analysis"]["top_title_keywords"][:10]])

        common_kws = Counter(all_hot_kws).most_common(10)

        return {
            "accounts_compared": len(results),
            "common_hot_keywords": common_kws,
            "best_performing": max(results, key=lambda x: x["basic_stats"].get("avg_likes", 0))["account"]["nickname"],
            "details": [
                {
                    "nickname": r["account"]["nickname"],
                    "followers": r["account"]["followers"],
                    "avg_likes": r["basic_stats"].get("avg_likes", 0),
                    "hot_rate": r["basic_stats"].get("hot_rate", 0),
                }
                for r in results
            ],
        }
