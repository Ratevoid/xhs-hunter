"""策略顾问：提供赚钱策略和变现建议"""
from typing import List, Dict, Optional
from .database import Database
from .data_tracker import DataTracker


# 变现策略库
MONETIZATION_STRATEGIES = {
    "stage_0_500": {
        "name": "冷启动期（0-500粉）",
        "monthly_income_target": "0-500元",
        "strategies": [
            {"name": "置换合作", "desc": "免费拿产品，发布测评笔记，积累案例和内容", "difficulty": "低"},
            {"name": "好物体验站", "desc": "申请官方好物体验，免费拿产品", "difficulty": "极低"},
            {"name": "虚拟资料销售", "desc": "卖简历模板、PPT模板、学习资料，零库存", "difficulty": "低"},
            {"name": "直发合作", "desc": "品牌提供素材直接发布，单篇50-300元，每月不超过3单", "difficulty": "低"},
        ],
        "focus": "积累内容和案例，测试内容方向，不要急于变现",
    },
    "stage_500_1000": {
        "name": "成长期（500-1000粉）",
        "monthly_income_target": "500-2000元",
        "strategies": [
            {"name": "小品牌商单", "desc": "主动联系小品牌，单篇100-500元", "difficulty": "中"},
            {"name": "带货佣金", "desc": "开通商品分享，挂相关产品链接", "difficulty": "低"},
            {"name": "虚拟资料升级", "desc": "推出付费资料包，9.9-49.9元", "difficulty": "低"},
            {"name": "通告平台接单", "desc": "在通告平台接KOC单，单篇100-300元", "difficulty": "低"},
        ],
        "focus": "冲刺1000粉开通蒲公英，同时开始带货",
    },
    "stage_1k_5k": {
        "name": "变现期（1000-5000粉）",
        "monthly_income_target": "2000-10000元",
        "strategies": [
            {"name": "蒲公英商单", "desc": "官方平台接单，千粉报价200-800元/篇", "difficulty": "中"},
            {"name": "带货佣金+直播", "desc": "图文带货+不定期直播，佣金收入", "difficulty": "中"},
            {"name": "知识付费入门", "desc": "推出低价课程/专栏，49-199元", "difficulty": "中高"},
            {"name": "私域引流", "desc": "引导到微信，做高客单咨询/服务", "difficulty": "中"},
        ],
        "focus": "商单为主，带货为辅，开始建立个人IP",
    },
    "stage_5k_1w": {
        "name": "增长期（5000-10000粉）",
        "monthly_income_target": "5000-20000元",
        "strategies": [
            {"name": "中高端商单", "desc": "报价500-2000元/篇，品牌主动找上门", "difficulty": "中"},
            {"name": "知识付费体系", "desc": "推出系统课程，199-999元，社群会员", "difficulty": "高"},
            {"name": "开薯店", "desc": "卖自有产品或精选好物，利润更高", "difficulty": "中高"},
            {"name": "品牌联名", "desc": "和品牌做联名产品或限定活动", "difficulty": "高"},
        ],
        "focus": "多元变现，建立IP护城河，提升客单价",
    },
    "stage_1w_plus": {
        "name": "成熟期（10000粉+）",
        "monthly_income_target": "10000-50000元+",
        "strategies": [
            {"name": "高端商单", "desc": "报价2000元+/篇，挑品牌合作", "difficulty": "中"},
            {"name": "自有品牌", "desc": "推出自有品牌产品，利润最大化", "difficulty": "高"},
            {"name": "线下活动", "desc": "线下沙龙、见面会、付费课程", "difficulty": "高"},
            {"name": "MCN/孵化", "desc": "孵化其他账号，做矩阵或MCN", "difficulty": "高"},
        ],
        "focus": "IP价值最大化，从个人到团队，从流量到品牌",
    },
}


# 各赛道变现策略
CATEGORY_STRATEGIES = {
    "职场搞钱": {
        "primary_monetization": "商单+知识付费",
        "ad_categories": ["AI工具", "办公软件", "在线教育", "银行卡", "电子消费品"],
        "avg_cpm": "高（品牌预算充足）",
        "tips": [
            "AI大模型品牌投放力度极猛，是当前最大金主",
            "知识付费转化率高，职场人愿意为提升付费",
            "可以做1对1职业咨询，客单价500-2000元/次",
        ],
    },
    "美妆护肤": {
        "primary_monetization": "商单+带货",
        "ad_categories": ["护肤品", "彩妆", "美容仪", "医美", "保健品"],
        "avg_cpm": "最高（美妆是小红书第一大广告品类）",
        "tips": [
            "佣金率高，部分产品佣金达20-30%",
            "品牌预算最充足，商单价格最高",
            "复购率高，适合做私域和长期带货",
        ],
    },
    "穿搭": {
        "primary_monetization": "带货+商单",
        "ad_categories": ["服装", "鞋包", "配饰", "电商平台"],
        "avg_cpm": "中高",
        "tips": [
            "带货转化好，用户看到就想买",
            "细分人群（微胖、小个子）竞争小、粉丝精准",
            "可以做穿搭付费社群或1对1穿搭咨询",
        ],
    },
    "母婴育儿": {
        "primary_monetization": "带货+商单+知识付费",
        "ad_categories": ["奶粉", "纸尿裤", "玩具", "早教", "儿童服饰"],
        "avg_cpm": "高（母婴品牌预算充足）",
        "tips": [
            "用户信任度高，转化率是所有赛道最高的之一",
            "内容生命周期长，从孕期到6岁都有需求",
            "可以做母婴好物团购，利润可观",
        ],
    },
    "家居好物": {
        "primary_monetization": "带货+商单",
        "ad_categories": ["家居用品", "收纳", "家电", "电商平台"],
        "avg_cpm": "中",
        "tips": [
            "门槛最低，不露脸也能做",
            "带货路径清晰，用户搜索意图强",
            "适合做矩阵号，覆盖不同细分场景",
        ],
    },
    "美食": {
        "primary_monetization": "带货+商单",
        "ad_categories": ["食材", "厨具", "调味品", "外卖平台", "预制菜"],
        "avg_cpm": "中",
        "tips": [
            "搜索量巨大，长尾流量稳定",
            "厨房用品和食材带货转化好",
            "可以做付费食谱或美食社群",
        ],
    },
    "AI工具": {
        "primary_monetization": "知识付费+商单+虚拟产品",
        "ad_categories": ["AI工具", "SaaS", "在线教育", "效率工具"],
        "avg_cpm": "高（科技品牌预算充足）",
        "tips": [
            "可卖提示词包、模板、教程，边际成本为零",
            "AI工具品牌投放力度大，商单多",
            "内容新颖，容易获得平台推荐",
        ],
    },
    "个人成长": {
        "primary_monetization": "知识付费+商单+社群",
        "ad_categories": ["书籍", "课程", "APP", "心理咨询"],
        "avg_cpm": "中高",
        "tips": [
            "粉丝粘性高，信任成本低",
            "容易打造高势能个人IP",
            "社群会员和1对1咨询客单价高",
        ],
    },
}


class StrategyAdvisor:
    """策略顾问"""

    def __init__(self, db: Database):
        self.db = db
        self.tracker = DataTracker(db)

    def get_stage_strategy(self, followers: int) -> Dict:
        """根据粉丝数获取对应阶段的变现策略"""
        if followers < 500:
            return MONETIZATION_STRATEGIES["stage_0_500"]
        elif followers < 1000:
            return MONETIZATION_STRATEGIES["stage_500_1000"]
        elif followers < 5000:
            return MONETIZATION_STRATEGIES["stage_1k_5k"]
        elif followers < 10000:
            return MONETIZATION_STRATEGIES["stage_5k_1w"]
        else:
            return MONETIZATION_STRATEGIES["stage_1w_plus"]

    def get_category_strategy(self, category: str) -> Dict:
        """获取赛道变现策略"""
        return CATEGORY_STRATEGIES.get(category, CATEGORY_STRATEGIES["职场搞钱"])

    def get_full_strategy(self, followers: int, category: str) -> Dict:
        """获取完整变现策略"""
        stage = self.get_stage_strategy(followers)
        cat = self.get_category_strategy(category)

        return {
            "current_stage": stage["name"],
            "monthly_income_target": stage["monthly_income_target"],
            "stage_focus": stage["focus"],
            "stage_strategies": stage["strategies"],
            "category_primary": cat["primary_monetization"],
            "category_ad_categories": cat["ad_categories"],
            "category_avg_cpm": cat["avg_cpm"],
            "category_tips": cat["tips"],
            "action_plan": self._generate_action_plan(followers, category, stage, cat),
        }

    def _generate_action_plan(self, followers: int, category: str,
                                stage: Dict, cat: Dict) -> List[Dict]:
        """生成行动计划"""
        plan = []

        # 内容策略
        plan.append({
            "phase": "内容策略",
            "actions": [
                f"每周发布3-5篇{category}相关内容",
                "标题前5字埋关键词，正文前100字埋长尾词",
                "每篇准备3个标题变体A/B测试",
                "封面使用{0}风格，文字清晰可读".format(
                    "专业风" if category in ["职场搞钱", "AI工具"] else "极简风"),
            ],
        })

        # 变现策略
        plan.append({
            "phase": "变现策略",
            "actions": [s["name"] + "：" + s["desc"] for s in stage["strategies"][:3]],
        })

        # 增长策略
        plan.append({
            "phase": "增长策略",
            "actions": [
                "积极回复每条评论，引导长评论（超15字权重更高）",
                "在同赛道爆款笔记下写有价值的评论引流",
                "每周做1篇大选题（清单合集/痛点解决）冲爆款",
                "关注5-10个对标账号，分析他们的爆款规律",
            ],
        })

        # 数据策略
        plan.append({
            "phase": "数据策略",
            "actions": [
                "每篇发布后24小时、72小时、7天记录数据",
                "重点关注收藏率（小红书核心指标，目标>5%）",
                "每周复盘，找出表现最好的内容类型，加大投入",
                "每月计算爆款率，目标>10%",
            ],
        })

        return plan

    def get_pricing_guide(self, followers: int) -> Dict:
        """获取商单报价指南"""
        if followers < 1000:
            return {"stage": "未开通蒲公英", "price_range": "置换/50-300元",
                    "tips": "可以接直发和置换，每月不超过3单"}
        elif followers < 5000:
            base = followers // 1000 * 200
            return {"stage": "KOC", "price_range": f"{base}-{base*3}元/篇",
                    "tips": "品牌方最爱投这个阶段，性价比最高，主动报价"}
        elif followers < 10000:
            base = followers // 1000 * 300
            return {"stage": "腰部KOL", "price_range": f"{base}-{base*2}元/篇",
                    "tips": "可以挑品牌了，优先接高客单、长期合作"}
        else:
            return {"stage": "头部KOL", "price_range": "2000元+/篇",
                    "tips": "品牌主动找上门，可以做年框合作和品牌联名"}

    def get_weekly_checklist(self) -> List[str]:
        """获取每周检查清单"""
        return [
            "发布3-5篇内容",
            "回复所有评论（目标评论率>3%）",
            "分析1-2个对标账号的爆款",
            "记录所有已发布内容的数据",
            "复盘上周内容，找出最佳表现类型",
            "主动联系1-2个品牌方谈合作",
            "更新选题库，补充10个新选题",
            "检查账号健康度（有无限流、违规）",
        ]
