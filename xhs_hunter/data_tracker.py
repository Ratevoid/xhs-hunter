"""数据追踪器：记录和分析发布后的数据"""
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from .database import Database
from .models import DataRecord


class DataTracker:
    """数据追踪器"""

    def __init__(self, db: Database):
        self.db = db

    def record(self, content_id: int, views: int = 0, likes: int = 0,
               comments: int = 0, collects: int = 0, shares: int = 0,
               followers_gained: int = 0, revenue: float = 0.0,
               notes: str = "", date: str = None) -> int:
        """记录一条数据"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        record = DataRecord(
            content_id=content_id,
            date=date,
            views=views,
            likes=likes,
            comments=comments,
            collects=collects,
            shares=shares,
            followers_gained=followers_gained,
            revenue=revenue,
            notes=notes,
        )
        return self.db.add_data_record(record)

    def get_content_stats(self, content_id: int) -> Dict:
        """获取单篇内容的统计数据"""
        records = self.db.get_data_records(content_id=content_id)
        if not records:
            return {"error": "暂无数据"}

        total_views = sum(r["views"] for r in records)
        total_likes = sum(r["likes"] for r in records)
        total_comments = sum(r["comments"] for r in records)
        total_collects = sum(r["collects"] for r in records)
        total_shares = sum(r["shares"] for r in records)
        total_followers = sum(r["followers_gained"] for r in records)
        total_revenue = sum(r["revenue"] for r in records)

        # 计算互动率
        engagement = total_likes + total_comments * 4 + total_collects + total_shares * 4
        engagement_rate = round(engagement / total_views * 100, 2) if total_views > 0 else 0

        # 计算收藏率（小红书核心指标）
        collect_rate = round(total_collects / total_views * 100, 2) if total_views > 0 else 0

        return {
            "content_id": content_id,
            "days_tracked": len(records),
            "total_views": total_views,
            "total_likes": total_likes,
            "total_comments": total_comments,
            "total_collects": total_collects,
            "total_shares": total_shares,
            "total_followers_gained": total_followers,
            "total_revenue": round(total_revenue, 2),
            "engagement_rate": engagement_rate,
            "collect_rate": collect_rate,
            "is_hot": self._is_hot(total_views, engagement_rate),
            "daily_records": records,
        }

    def get_daily_report(self, date: str = None) -> Dict:
        """获取日报"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        summary = self.db.get_daily_summary(date)
        records = self.db.get_data_records(start_date=date, end_date=date)

        # 计算整体指标
        total_views = summary.get("total_views", 0) or 0
        total_likes = summary.get("total_likes", 0) or 0
        total_comments = summary.get("total_comments", 0) or 0
        total_collects = summary.get("total_collects", 0) or 0
        total_followers = summary.get("total_followers", 0) or 0
        total_revenue = summary.get("total_revenue", 0) or 0

        return {
            "date": date,
            "posts_count": summary.get("posts_count", 0) or 0,
            "total_views": total_views,
            "total_likes": total_likes,
            "total_comments": total_comments,
            "total_collects": total_collects,
            "total_followers_gained": total_followers,
            "total_revenue": round(total_revenue, 2),
            "avg_engagement_rate": self._calc_avg_engagement(records),
            "top_performing": self._get_top_content(records, limit=3),
            "records": records,
        }

    def get_weekly_report(self, end_date: str = None) -> Dict:
        """获取周报"""
        if end_date is None:
            end_date = datetime.now()
        else:
            end_date = datetime.strptime(end_date, "%Y-%m-%d")

        start_date = (end_date - timedelta(days=7)).strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")

        records = self.db.get_data_records(start_date=start_date, end_date=end_str)

        if not records:
            return {"error": "本周暂无数据", "start_date": start_date, "end_date": end_str}

        # 按天汇总
        daily_data = {}
        for r in records:
            d = r["date"]
            if d not in daily_data:
                daily_data[d] = {"views": 0, "likes": 0, "comments": 0,
                                  "collects": 0, "followers": 0, "revenue": 0}
            daily_data[d]["views"] += r["views"]
            daily_data[d]["likes"] += r["likes"]
            daily_data[d]["comments"] += r["comments"]
            daily_data[d]["collects"] += r["collects"]
            daily_data[d]["followers"] += r["followers_gained"]
            daily_data[d]["revenue"] += r["revenue"]

        total_views = sum(d["views"] for d in daily_data.values())
        total_likes = sum(d["likes"] for d in daily_data.values())
        total_collects = sum(d["collects"] for d in daily_data.values())
        total_followers = sum(d["followers"] for d in daily_data.values())
        total_revenue = sum(d["revenue"] for d in daily_data.values())

        return {
            "start_date": start_date,
            "end_date": end_str,
            "daily_data": daily_data,
            "total_views": total_views,
            "total_likes": total_likes,
            "total_collects": total_collects,
            "total_followers_gained": total_followers,
            "total_revenue": round(total_revenue, 2),
            "avg_daily_views": round(total_views / 7, 0),
            "best_day": max(daily_data.items(), key=lambda x: x[1]["views"])[0] if daily_data else None,
            "trend": self._calc_trend(daily_data),
        }

    def get_monthly_report(self, year: int = None, month: int = None) -> Dict:
        """获取月报"""
        now = datetime.now()
        if year is None:
            year = now.year
        if month is None:
            month = now.month

        start_date = f"{year}-{month:02d}-01"
        if month == 12:
            end_date = f"{year+1}-01-01"
        else:
            end_date = f"{year}-{month+1:02d}-01"

        records = self.db.get_data_records(start_date=start_date, end_date=end_date)

        if not records:
            return {"error": "本月暂无数据", "year": year, "month": month}

        total_views = sum(r["views"] for r in records)
        total_likes = sum(r["likes"] for r in records)
        total_collects = sum(r["collects"] for r in records)
        total_followers = sum(r["followers_gained"] for r in records)
        total_revenue = sum(r["revenue"] for r in records)

        # 按内容统计
        content_stats = {}
        for r in records:
            cid = r["content_id"]
            if cid not in content_stats:
                content_stats[cid] = {"views": 0, "likes": 0, "collects": 0, "revenue": 0}
            content_stats[cid]["views"] += r["views"]
            content_stats[cid]["likes"] += r["likes"]
            content_stats[cid]["collects"] += r["collects"]
            content_stats[cid]["revenue"] += r["revenue"]

        # 找出爆款
        hot_contents = [cid for cid, s in content_stats.items()
                       if s["views"] > 10000 or s["collects"] / max(s["views"], 1) > 0.05]

        return {
            "year": year,
            "month": month,
            "total_views": total_views,
            "total_likes": total_likes,
            "total_collects": total_collects,
            "total_followers_gained": total_followers,
            "total_revenue": round(total_revenue, 2),
            "posts_count": len(content_stats),
            "hot_contents": hot_contents,
            "hot_rate": round(len(hot_contents) / max(len(content_stats), 1) * 100, 1),
            "best_content": max(content_stats.items(), key=lambda x: x[1]["views"])[0] if content_stats else None,
            "content_ranking": sorted(content_stats.items(), key=lambda x: x[1]["views"], reverse=True)[:10],
        }

    def _is_hot(self, views: int, engagement_rate: float) -> bool:
        """判断是否爆款"""
        return views > 10000 or (views > 1000 and engagement_rate > 10)

    def _calc_avg_engagement(self, records: List[Dict]) -> float:
        """计算平均互动率"""
        if not records:
            return 0.0
        rates = []
        for r in records:
            if r["views"] > 0:
                engagement = r["likes"] + r["comments"] * 4 + r["collects"] + r["shares"] * 4
                rates.append(engagement / r["views"] * 100)
        return round(sum(rates) / len(rates), 2) if rates else 0.0

    def _get_top_content(self, records: List[Dict], limit: int = 3) -> List[Dict]:
        """获取表现最好的内容"""
        content_views = {}
        for r in records:
            cid = r["content_id"]
            content_views[cid] = content_views.get(cid, 0) + r["views"]
        top = sorted(content_views.items(), key=lambda x: x[1], reverse=True)[:limit]
        return [{"content_id": cid, "views": views} for cid, views in top]

    def _calc_trend(self, daily_data: Dict) -> str:
        """计算趋势"""
        if len(daily_data) < 2:
            return "数据不足"
        sorted_days = sorted(daily_data.items())
        first_half = sorted_days[:len(sorted_days)//2]
        second_half = sorted_days[len(sorted_days)//2:]
        first_avg = sum(d["views"] for _, d in first_half) / max(len(first_half), 1)
        second_avg = sum(d["views"] for _, d in second_half) / max(len(second_half), 1)
        if second_avg > first_avg * 1.2:
            return "上升趋势 📈"
        elif second_avg < first_avg * 0.8:
            return "下降趋势 📉"
        else:
            return "平稳趋势 ➡️"

    def export_report(self, report_type: str = "daily", output_path: str = None) -> str:
        """导出报告为JSON"""
        if report_type == "daily":
            report = self.get_daily_report()
        elif report_type == "weekly":
            report = self.get_weekly_report()
        elif report_type == "monthly":
            report = self.get_monthly_report()
        else:
            report = {"error": f"不支持的报告类型: {report_type}"}

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                json.dump(report, f, ensure_ascii=False, indent=2)

        return json.dumps(report, ensure_ascii=False, indent=2)
