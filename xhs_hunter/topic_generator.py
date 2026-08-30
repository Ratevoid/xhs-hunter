"""选题生成器：基于对标账号分析和爆款公式生成选题"""
import random
from typing import List, Dict, Optional
from .database import Database
from .models import Topic
from .account_analyzer import AccountAnalyzer


# 8大爆款选题公式
TOPIC_FORMULAS = {
    "pain_point": {
        "name": "痛点解决型",
        "templates": [
            "别再{wrong_action}了！{correct_action}才是正确做法",
            "{pain_point}怎么办？3分钟教你{solution}",
            "终于解决了{pain_point}的难题，方法分享给你",
            "{target_audience}必看！{pain_point}的核心误区",
        ],
        "description": "精准戳痛点+给方案，搜索流量稳定",
    },
    "list": {
        "name": "清单汇总型",
        "templates": [
            "{number}个{category}推荐，第{rank}个绝了",
            "私藏的{number}个{category}｜{target_audience}必存",
            "{number}个{category}大合集｜挑战人类有多{adjective}",
            "做{category}这么久，这{number}个最值得",
        ],
        "description": "数字+清单，收藏率极高",
    },
    "number_result": {
        "name": "数字量化/结果展示型",
        "templates": [
            "{time}天{action}，{result}变化太明显了",
            "从{from_state}到{to_state}，我做对了这{number}件事",
            "坚持{action}{time}天，终于{result}",
            "{number}天{action}计划｜{target_audience}跟练",
        ],
        "description": "直接亮结果，降低行动门槛",
    },
    "question": {
        "name": "提问好奇型",
        "templates": [
            "为什么{common_belief}？90%的人都错了",
            "{target_audience}必看｜{question}？答案在这里",
            "你是不是也{common_problem}？原因找到了",
            "{question}？这个博主的方法太绝了",
        ],
        "description": "提问式互动率比陈述句高22%",
    },
    "emotion": {
        "name": "情绪共鸣型",
        "templates": [
            "终于找到适合{target_audience}的{category}了😭",
            "谁懂啊！这个{thing}治好我的{problem}",
            "{age}岁才明白，{insight}",
            "作为一个{identity}，我真的太需要这个了",
        ],
        "description": "情绪是第一传播力，评论多",
    },
    "counterintuitive": {
        "name": "反常识/颠覆认知型",
        "templates": [
            "别再{common_action}了！越{action}越{negative_result}",
            "{common_belief}？其实恰恰相反",
            "省钱反而更穷？这{number}个消费观害了很多人",
            "颠覆认知｜{surprising_fact}",
        ],
        "description": "与固有认知冲突，激发讨论",
    },
    "comparison": {
        "name": "对比/前后变化型",
        "templates": [
            "{before}vs{after}｜{number}块钱{transformation}",
            "做{action}前vs做{action}后｜{result}",
            "{option_a}vs{option_b}｜{target_audience}怎么选",
            "普通人vs{target_state}｜差距就在这{number}点",
        ],
        "description": "直观变化最有说服力",
    },
    "tutorial": {
        "name": "教程/步骤型",
        "templates": [
            "手把手教你{action}｜{time}分钟出结果",
            "{action}教程｜手残党也能学会",
            "一看就会的{action}方法｜{target_audience}收藏",
            "{action}的正确姿势｜{number}步搞定",
        ],
        "description": "明确告诉用户看完就能学会",
    },
}


# 各赛道的关键词库
CATEGORY_KEYWORDS = {
    "职场搞钱": {
        "pain_points": ["加班", "工资低", "晋升难", "同事关系", "面试", "跳槽", "副业", "存钱"],
        "solutions": ["效率提升", "职场沟通", "简历优化", "面试技巧", "副业推荐", "理财方法"],
        "audiences": ["打工人", "应届生", "职场新人", "30岁职场人", "互联网人"],
    },
    "美妆护肤": {
        "pain_points": ["长痘", "暗沉", "卡粉", "敏感肌", "毛孔粗大", "黑头", "黑眼圈"],
        "solutions": ["护肤步骤", "化妆教程", "产品推荐", "成分分析", "平价替代"],
        "audiences": ["学生党", "油皮", "干皮", "敏感肌", "黄黑皮", "新手化妆"],
    },
    "穿搭": {
        "pain_points": ["微胖", "小个子", "梨形身材", "肩宽", "腿粗", "不会搭配"],
        "solutions": ["显瘦穿搭", "通勤穿搭", "约会穿搭", "平价穿搭", "一衣多穿"],
        "audiences": ["微胖女生", "小个子", "梨形身材", "学生党", "打工人"],
    },
    "母婴育儿": {
        "pain_points": ["夜醒", "辅食", "早教", "分离焦虑", "产后恢复", "育儿观念冲突"],
        "solutions": ["辅食食谱", "早教方法", "睡眠训练", "育儿好物", "亲子游戏"],
        "audiences": ["新手妈妈", "二胎妈妈", "职场妈妈", "准妈妈", "宝爸"],
    },
    "家居好物": {
        "pain_points": ["收纳难", "租房改造", "打扫累", "空间小", "甲醛", "噪音"],
        "solutions": ["收纳神器", "清洁好物", "租房改造", "智能家居", "平价好物"],
        "audiences": ["租房党", "小户型", "宝妈", "懒人", "精致男孩"],
    },
    "美食": {
        "pain_points": ["不知道吃什么", "减脂餐难吃", "做饭麻烦", "外卖贵", "厨房小白"],
        "solutions": ["快手菜", "减脂餐", "空气炸锅食谱", "预制菜", "一人食"],
        "audiences": ["上班族", "学生党", "减脂人", "厨房小白", "宝妈"],
    },
    "AI工具": {
        "pain_points": ["效率低", "不会写文案", "做图难", "信息过载", "重复劳动"],
        "solutions": ["AI工具推荐", "提示词教程", "工作流优化", "AI副业", "效率提升"],
        "audiences": ["打工人", "自媒体人", "学生党", "创业者", "设计师"],
    },
    "个人成长": {
        "pain_points": ["焦虑", "迷茫", "拖延", "自卑", "人际关系", "时间不够用"],
        "solutions": ["时间管理", "认知提升", "心理学", "沟通技巧", "习惯养成"],
        "audiences": ["大学生", "职场新人", "25岁女生", "内向者", "完美主义者"],
    },
}


class TopicGenerator:
    """选题生成器"""

    def __init__(self, db: Database):
        self.db = db
        self.analyzer = AccountAnalyzer(db)

    def generate_from_account(self, account_id: int, count: int = 10,
                                category: str = None) -> List[Topic]:
        """基于对标账号生成选题"""
        analysis = self.analyzer.analyze_account(account_id)
        if "error" in analysis:
            return []

        account = analysis["account"]
        cat = category or account.get("category", "职场搞钱")
        cat_keywords = CATEGORY_KEYWORDS.get(cat, CATEGORY_KEYWORDS["职场搞钱"])

        # 从爆款笔记中提取灵感
        hot_titles = analysis["hot_analysis"].get("sample_titles", [])
        top_kws = [kw for kw, _ in analysis["hot_analysis"].get("top_title_keywords", [])[:10]]

        topics = []
        formulas = list(TOPIC_FORMULAS.items())

        for i in range(count):
            formula_key, formula = random.choice(formulas)
            template = random.choice(formula["templates"])

            # 填充模板变量
            title = self._fill_template(template, cat_keywords, top_kws, cat)

            # 计算潜力评分
            potential = self._calc_potential_score(title, formula_key, top_kws)

            topic = Topic(
                title=title,
                category=cat,
                formula_type=formula["name"],
                keywords=self._extract_topic_keywords(title, top_kws),
                target_audience=random.choice(cat_keywords["audiences"]),
                pain_point=random.choice(cat_keywords["pain_points"]),
                solution=random.choice(cat_keywords["solutions"]),
                potential_score=potential,
                status="pending",
            )
            topic.id = self.db.add_topic(topic)
            topics.append(topic)

        return sorted(topics, key=lambda t: t.potential_score, reverse=True)

    def generate_by_category(self, category: str, count: int = 10) -> List[Topic]:
        """按赛道直接生成选题"""
        cat_keywords = CATEGORY_KEYWORDS.get(category, CATEGORY_KEYWORDS["职场搞钱"])
        topics = []
        formulas = list(TOPIC_FORMULAS.items())

        for i in range(count):
            formula_key, formula = random.choice(formulas)
            template = random.choice(formula["templates"])
            title = self._fill_template(template, cat_keywords, [], category)
            potential = self._calc_potential_score(title, formula_key, [])

            topic = Topic(
                title=title,
                category=category,
                formula_type=formula["name"],
                keywords=self._extract_topic_keywords(title, []),
                target_audience=random.choice(cat_keywords["audiences"]),
                pain_point=random.choice(cat_keywords["pain_points"]),
                solution=random.choice(cat_keywords["solutions"]),
                potential_score=potential,
                status="pending",
            )
            topic.id = self.db.add_topic(topic)
            topics.append(topic)

        return sorted(topics, key=lambda t: t.potential_score, reverse=True)

    def _fill_template(self, template: str, cat_keywords: Dict,
                        hot_kws: List[str], category: str) -> str:
        """填充选题模板变量"""
        import re

        replacements = {
            "wrong_action": random.choice(["瞎努力", "熬夜加班", "乱花钱", "跟风买"]),
            "correct_action": random.choice(["这样做", "用这个方法", "换个思路"]),
            "pain_point": random.choice(cat_keywords.get("pain_points", ["焦虑"])),
            "solution": random.choice(cat_keywords.get("solutions", ["提升自己"])),
            "target_audience": random.choice(cat_keywords.get("audiences", ["普通人"])),
            "category": category,
            "number": random.choice(["3", "5", "7", "8", "10", "12"]),
            "rank": random.choice(["2", "3", "5"]),
            "adjective": random.choice(["懒", "精致", "会买", "会生活"]),
            "time": random.choice(["7", "14", "21", "30", "100"]),
            "action": random.choice(["早起", "读书", "运动", "记账", "学英语", "做副业"]),
            "result": random.choice(["身材", "收入", "气质", "皮肤", "心态"]),
            "from_state": random.choice(["0", "月薪5k", "零基础", "小透明"]),
            "to_state": random.choice(["1", "月薪3w", "熟练掌握", "万粉博主"]),
            "common_belief": random.choice(["努力就能成功", "贵的就是好的", "越省越有钱"]),
            "question": random.choice(["为什么你总是存不下钱", "为什么别人升职比你快", "为什么你的笔记没人看"]),
            "common_problem": random.choice(["加班到深夜", "工资月月光", "越努力越焦虑"]),
            "age": random.choice(["20", "25", "30", "35"]),
            "insight": random.choice(["女生一定要有钱", "选择比努力重要", "身体健康才是本钱"]),
            "identity": random.choice(["打工人", "宝妈", "学生党", "INFP", "完美主义者"]),
            "thing": random.choice(["收纳盒", "计划表", "保温杯", "笔记本"]),
            "problem": random.choice(["强迫症", "拖延症", "焦虑", "选择困难"]),
            "common_action": random.choice(["日更", "追热点", "买贵的护肤品", "节食减肥"]),
            "negative_result": random.choice(["越穷", "越丑", "越焦虑", "越没效果"]),
            "surprising_fact": random.choice(["越省钱越穷", "睡得少反而更累", "多喝水不一定好"]),
            "before": random.choice(["改造前", "素颜", "做之前", "以前"]),
            "after": random.choice(["改造后", "化妆", "做之后", "现在"]),
            "transformation": random.choice(["大变样", "提升幸福感", "焕然一新"]),
            "option_a": random.choice(["平价款", "早睡", "自己做饭"]),
            "option_b": random.choice(["贵价款", "熬夜", "点外卖"]),
            "target_state": random.choice(["精致女孩", "高效人士", "有钱人"]),
        }

        # 如果有爆款关键词，优先使用
        if hot_kws:
            replacements["category"] = random.choice(hot_kws + [category])

        result = template
        for key, value in replacements.items():
            result = result.replace("{" + key + "}", str(value))

        # 清理未替换的变量
        result = re.sub(r"\{[^}]+\}", "", result)
        return result.strip()

    def _calc_potential_score(self, title: str, formula_type: str,
                                hot_kws: List[str]) -> float:
        """计算选题潜力评分（0-100）"""
        score = 50.0  # 基础分

        # 标题长度加分（15-25字最佳）
        if 15 <= len(title) <= 25:
            score += 10
        elif 10 <= len(title) <= 30:
            score += 5

        # 包含数字加分
        import re
        if re.search(r"\d+", title):
            score += 8

        # 包含爆款关键词加分
        if hot_kws:
            title_lower = title.lower()
            match_count = sum(1 for kw in hot_kws if kw.lower() in title_lower)
            score += min(match_count * 5, 15)

        # 公式类型权重
        formula_weights = {
            "pain_point": 1.1,
            "list": 1.15,
            "number_result": 1.05,
            "question": 1.1,
            "emotion": 1.08,
            "counterintuitive": 1.12,
            "comparison": 1.05,
            "tutorial": 1.0,
        }
        score *= formula_weights.get(formula_type, 1.0)

        return round(min(score, 100), 1)

    def _extract_topic_keywords(self, title: str, hot_kws: List[str]) -> List[str]:
        """提取选题关键词"""
        from .utils import extract_keywords
        kws = extract_keywords(title)
        # 加入匹配的爆款关键词
        for kw in hot_kws:
            if kw in title and kw not in kws:
                kws.insert(0, kw)
        return kws[:8]

    def get_formula_list(self) -> List[Dict]:
        """获取所有选题公式列表"""
        return [
            {"key": k, "name": v["name"], "description": v["description"],
             "templates": v["templates"]}
            for k, v in TOPIC_FORMULAS.items()
        ]

    def get_categories(self) -> List[str]:
        """获取支持的赛道列表"""
        return list(CATEGORY_KEYWORDS.keys())
