"""文案生成器：生成小红书风格的完整文案"""
import random
from typing import List, Dict, Optional
from .database import Database
from .models import Topic, Content
from .topic_generator import CATEGORY_KEYWORDS


# 小红书文案风格模板
COPY_TEMPLATES = {
    "pain_point": {
        "opening": [
            "有没有人和我一样，{pain_point}？😭",
            "我真的被{pain_point}困扰了太久了！",
            "{pain_point}的姐妹举个手！我找到解决办法了！",
            "之前一直{pain_point}，直到我发现了这个方法…",
        ],
        "body": [
            "试了很多方法都没用，直到最近开始{solution}，真的绝了！",
            "总结了{number}个关键点，每一个都是亲测有效：",
            "其实方法很简单，就{number}步，跟着做就行：",
        ],
        "ending": [
            "坚持了{time}天，变化真的太大了！姐妹们快冲！",
            "亲测有效，{target_audience}一定要试试！有问题评论区问我～",
            "希望这篇能帮到和我一样{pain_point}的你！收藏起来慢慢看❤️",
        ],
    },
    "list": {
        "opening": [
            "做{category}这么久，整理了{number}个真心推荐的！",
            "私藏的{number}个{category}分享给你们，每一个都超好用！",
            "被问爆的{category}清单来了！{number}个全是精华～",
        ],
        "body": [
            "话不多说，直接上清单：",
            "按推荐度排序，第{rank}个我真的回购无数次：",
            "每一个都写了使用感受，按需种草：",
        ],
        "ending": [
            "以上就是我的{number}个{category}推荐啦！有同款的姐妹评论区集合～",
            "如果觉得有用记得收藏哦！后续还会更新更多{category}干货❤️",
            "{target_audience}快码住！还有什么想看的评论区告诉我～",
        ],
    },
    "tutorial": {
        "opening": [
            "好多人问我{action}是怎么做的，今天出个详细教程！",
            "手把手教你{action}，{target_audience}一看就会！",
            "终于把{action}的方法整理出来了，{time}分钟就能学会！",
        ],
        "body": [
            "准备工作很简单，需要的东西都列在下面了：",
            "步骤来了，跟着做就行，超简单：",
            "我把整个过程拆成了{number}步，每一步都有图：",
        ],
        "ending": [
            "是不是超简单！快去试试，有问题评论区问我～",
            "学会了的姐妹记得来交作业！期待看到你们的成果❤️",
            "收藏起来慢慢练！还有什么想学的评论区告诉我～",
        ],
    },
    "emotion": {
        "opening": [
            "谁懂啊！{target_audience}真的太需要这个了😭",
            "作为一个{identity}，我真的被这个{thing}治愈了！",
            "{age}岁才明白，{insight}，今天想和你们聊聊…",
        ],
        "body": [
            "事情是这样的…",
            "想和你们分享我的真实感受：",
            "这段时间想了很多，总结了{number}点心得：",
        ],
        "ending": [
            "希望每个{target_audience}都能好好爱自己！评论区聊聊你的故事～",
            "如果你也有同感，点个赞让我知道不是一个人❤️",
            "写这篇的时候哭了好几次，希望能给你一点力量。加油！",
        ],
    },
    "number_result": {
        "opening": [
            "坚持{action}{time}天了，来给你们交作业！",
            "从{from_state}到{to_state}，我只用了{time}天！",
            "{time}天前我还是{from_state}，现在已经{to_state}了…",
        ],
        "body": [
            "很多人问我怎么做到的，其实就{number}件事：",
            "分享一下我的每日计划，照着做你也可以：",
            "中间也想过放弃，但这{number}个方法让我坚持下来了：",
        ],
        "ending": [
            "{time}天真的变化很大！{target_audience}一起加油，评论区打卡～",
            "方法都写在上面了，收藏起来开始行动！有问题问我❤️",
            "下一步目标是{next_goal}，有一起的姐妹吗？",
        ],
    },
}


class CopyGenerator:
    """文案生成器"""

    def __init__(self, db: Database):
        self.db = db

    def generate(self, topic: Topic, style: str = None) -> Dict:
        """基于选题生成完整文案"""
        category = topic.category or "职场搞钱"
        cat_keywords = CATEGORY_KEYWORDS.get(category, CATEGORY_KEYWORDS["职场搞钱"])

        # 选择文案风格模板
        formula_map = {
            "痛点解决型": "pain_point",
            "清单汇总型": "list",
            "教程/步骤型": "tutorial",
            "情绪共鸣型": "emotion",
            "数字量化/结果展示型": "number_result",
        }
        template_key = style or formula_map.get(topic.formula_type, "pain_point")
        template = COPY_TEMPLATES.get(template_key, COPY_TEMPLATES["pain_point"])

        # 生成各部分
        opening = self._fill(random.choice(template["opening"]), topic, cat_keywords)
        body_intro = self._fill(random.choice(template["body"]), topic, cat_keywords)
        body_points = self._generate_body_points(topic, cat_keywords)
        ending = self._fill(random.choice(template["ending"]), topic, cat_keywords)

        # 生成标签
        tags = self._generate_tags(topic, category)

        # 组合完整文案
        full_body = f"{opening}\n\n{body_intro}\n\n{body_points}\n\n{ending}\n\n{tags}"

        return {
            "title": topic.title,
            "opening": opening,
            "body_intro": body_intro,
            "body_points": body_points,
            "ending": ending,
            "tags": tags,
            "full_body": full_body,
            "word_count": len(full_body),
        }

    def _fill(self, text: str, topic: Topic, cat_keywords: Dict) -> str:
        """填充文案模板变量"""
        import re
        replacements = {
            "pain_point": topic.pain_point or random.choice(cat_keywords["pain_points"]),
            "solution": topic.solution or random.choice(cat_keywords["solutions"]),
            "target_audience": topic.target_audience or random.choice(cat_keywords["audiences"]),
            "category": topic.category or "职场搞钱",
            "number": random.choice(["3", "5", "7", "8"]),
            "rank": random.choice(["2", "3"]),
            "time": random.choice(["7", "14", "21", "30"]),
            "action": random.choice(["早起", "读书", "运动", "记账", "学技能"]),
            "result": random.choice(["身材", "收入", "气质", "皮肤"]),
            "from_state": random.choice(["0基础", "月薪5k", "小透明"]),
            "to_state": random.choice(["熟练掌握", "月薪3w", "万粉博主"]),
            "age": random.choice(["20", "25", "30"]),
            "insight": random.choice(["女生一定要有钱", "选择比努力重要"]),
            "identity": random.choice(["打工人", "宝妈", "学生党", "INFP"]),
            "thing": random.choice(["收纳盒", "计划表", "保温杯"]),
            "next_goal": random.choice(["月入过万", "粉丝破万", "瘦到90斤"]),
        }
        result = text
        for key, value in replacements.items():
            result = result.replace("{" + key + "}", str(value))
        result = re.sub(r"\{[^}]+\}", "", result)
        return result.strip()

    def _generate_body_points(self, topic: Topic, cat_keywords: Dict) -> str:
        """生成正文要点"""
        points = []
        point_templates = [
            "① {point}：{detail}",
            "② {point}：{detail}",
            "③ {point}：{detail}",
            "④ {point}：{detail}",
            "⑤ {point}：{detail}",
        ]

        # 根据赛道生成具体要点
        point_contents = self._get_point_contents(topic.category or "职场搞钱")

        for i, (point, detail) in enumerate(point_contents[:5]):
            points.append(point_templates[i].format(point=point, detail=detail))

        return "\n".join(points)

    def _get_point_contents(self, category: str) -> List[tuple]:
        """获取各赛道的正文要点内容"""
        contents = {
            "职场搞钱": [
                ("找准方向", "不要盲目努力，先想清楚自己的核心竞争力是什么"),
                ("提升效率", "用对工具比加班更重要，推荐几个亲测好用的效率工具"),
                ("搞好关系", "职场沟通是一门艺术，学会这几招少走很多弯路"),
                ("发展副业", "工资不是唯一收入，利用下班时间发展第二曲线"),
                ("学会理财", "赚得多不如存得多，从记账开始建立理财意识"),
            ],
            "美妆护肤": [
                ("清洁到位", "卸妆比化妆更重要，选对卸妆产品是好皮肤的第一步"),
                ("补水保湿", "皮肤喝饱水才会透亮，面膜和精华不能少"),
                ("防晒必做", "防晒是抗老的关键，一年四季都不能偷懒"),
                ("选对产品", "不是越贵越好，适合自己肤质的才是最好的"),
                ("规律作息", "熬夜是皮肤最大杀手，早睡比任何护肤品都管用"),
            ],
            "穿搭": [
                ("了解身材", "先搞清楚自己的身材类型，扬长避短是关键"),
                ("基础款优先", "投资几件质量好的基础款，怎么搭都不会错"),
                ("配色技巧", "全身不超过3个颜色，同色系搭配最显高级"),
                ("利用配饰", "一条丝巾、一顶帽子就能让整体造型升级"),
                ("自信最重要", "穿什么都不如自信好看，找到属于自己的风格"),
            ],
            "母婴育儿": [
                ("科学喂养", "按需喂养比按时喂养更重要，宝宝饿了会给信号"),
                ("睡眠训练", "建立固定的睡前仪式，帮宝宝养成良好的睡眠习惯"),
                ("早教启蒙", "0-3岁是大脑发育关键期，亲子游戏比早教班更重要"),
                ("辅食添加", "6个月开始添加辅食，由稀到稠、由单一到多样"),
                ("妈妈也要爱自己", "照顾好自己才能更好地照顾宝宝，不要忘了自我关怀"),
            ],
            "家居好物": [
                ("收纳是关键", "东西再多也不怕，学会分类收纳让家变大一倍"),
                ("清洁有技巧", "选对清洁工具，打扫卫生也可以很轻松"),
                ("灯光很重要", "不同区域用不同灯光，氛围感立刻就上来了"),
                ("绿植添生机", "几盆绿植就能让家充满生命力，还好养活"),
                ("香薰提升幸福感", "回到家闻到喜欢的味道，一天的疲惫都没了"),
            ],
            "美食": [
                ("备菜很重要", "周末花1小时备菜，工作日做饭省一半时间"),
                ("调料是灵魂", "家里常备这几种调料，小白也能做出大厨味道"),
                ("火候要掌握", "大火快炒、小火慢炖，不同菜品用不同火候"),
                ("摆盘加分", "同样的菜，好好摆盘瞬间高级感拉满"),
                ("剩菜改造", "剩饭菜不要扔，简单改造就是一道新菜"),
            ],
            "AI工具": [
                ("选对工具", "不是所有AI工具都好用，这几个是我每天都在用的"),
                ("提示词是关键", "同样的工具，会写提示词和不会写效果差10倍"),
                ("组合使用", "单个工具有局限，组合使用才能发挥最大威力"),
                ("建立工作流", "把AI融入日常工作流，效率提升不止一倍"),
                ("持续学习", "AI更新太快，保持学习才能不被淘汰"),
            ],
            "个人成长": [
                ("时间管理", "时间花在哪里，你就会成为什么样的人"),
                ("持续阅读", "每天读30分钟书，一年后你会感谢现在的自己"),
                ("定期复盘", "每周花1小时复盘，比盲目努力100小时更有用"),
                ("走出舒适区", "成长都发生在舒适区边缘，勇敢尝试新事物"),
                ("保持心态", "接受自己的不完美，慢慢来比较快"),
            ],
        }
        return contents.get(category, contents["职场搞钱"])

    def _generate_tags(self, topic: Topic, category: str) -> str:
        """生成标签"""
        base_tags = [category, topic.target_audience or "干货分享"]
        extra_tags = ["小红书", "分享", "收藏", "干货"]
        if topic.keywords:
            extra_tags = topic.keywords[:3] + extra_tags

        all_tags = base_tags + extra_tags
        # 去重
        seen = set()
        unique_tags = []
        for t in all_tags:
            if t and t not in seen and len(t) <= 10:
                seen.add(t)
                unique_tags.append(t)

        return " ".join(f"#{t}" for t in unique_tags[:8])

    def generate_title_variants(self, base_title: str, count: int = 5) -> List[str]:
        """生成标题变体（A/B测试用）"""
        variants = [base_title]

        # 变体1：加数字
        import re
        if not re.search(r"\d+", base_title):
            variants.append(f"{random.choice(['3', '5', '7'])}个{base_title}")

        # 变体2：加emoji
        emoji = random.choice(["😭", "🔥", "💯", "✨", "👍"])
        variants.append(f"{base_title}{emoji}")

        # 变体3：加人群标签
        variants.append(f"{random.choice(['打工人', '学生党', '宝妈'])}必看｜{base_title}")

        # 变体4：反问式
        variants.append(f"{base_title}？答案在这里")

        return variants[:count]
