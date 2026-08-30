"""AI资讯文案生成器：基于GitHub热门项目生成小红书风格文案"""
import random
from typing import List, Dict, Optional
from .github_trending import GitHubProject, GitHubTrendingFinder


# AI资讯文案模板
AI_COPY_TEMPLATES = {
    "tool_review": {
        "name": "工具测评型",
        "opening": [
            "发现一个神仙AI工具！{stars}星，用了直接回不去了😭",
            "这个{stars}星的AI项目太绝了，效率直接翻倍！",
            "刷GitHub发现一个宝藏AI工具，{stars}星，强烈推荐！",
            "找了很久的AI工具终于找到了！{stars}星，免费开源！",
        ],
        "body": [
            "📌 是什么：{description}",
            "🔥 为什么火：{why_viral}",
            "💡 能干嘛：{use_cases}",
            "👥 适合谁：{target_audience}",
            "⚡ 入门难度：{difficulty}",
        ],
        "ending": [
            "地址放评论区了，需要的姐妹自取！收藏起来慢慢研究❤️",
            "亲测好用，建议先收藏再看！有问题评论区问我～",
            "AI时代真的来了，学会用工具少走10年弯路！冲！",
        ],
    },
    "news_break": {
        "name": "资讯速报型",
        "opening": [
            "🚨 AI圈大事件！{stars}星新项目突然爆火",
            "刚刷到！这个AI项目一周涨了{stars}星，什么来头？",
            "AI圈又炸了！{stars}星开源项目，大厂都在关注",
            "🔥 最新AI资讯：这个项目正在刷屏，{stars}星！",
        ],
        "body": [
            "📌 项目名称：{name}",
            "📝 一句话介绍：{description}",
            "🔥 爆火原因：{why_viral}",
            "💡 核心亮点：{use_cases}",
            "📊 数据：{stars}星 / {forks}叉 / {issues}个Issue",
        ],
        "ending": [
            "AI发展太快了，一天不看就落伍！关注我，每天分享最新AI资讯🔥",
            "你觉得这个项目能火多久？评论区聊聊～",
            "收藏起来，周末研究一下！需要教程的扣1❤️",
        ],
    },
    "tutorial": {
        "name": "新手教程型",
        "opening": [
            "手把手教你用这个{stars}星AI工具，小白也能学会！",
            "零代码！用这个{stars}星AI工具，5分钟搭建自己的AI助手",
            "终于把这个{stars}星AI工具玩明白了，教程来了！",
            "不用写代码！这个{stars}星AI工具，普通人也能用明白",
        ],
        "body": [
            "📌 工具介绍：{description}",
            "🔧 准备工作：{difficulty}入门，需要{prerequisites}",
            "📝 步骤1：{step1}",
            "📝 步骤2：{step2}",
            "📝 步骤3：{step3}",
            "💡 进阶玩法：{use_cases}",
        ],
        "ending": [
            "是不是超简单！快去试试，有问题评论区问我～",
            "学会了的姐妹来交作业！期待看到你们的成果❤️",
            "收藏起来慢慢练！还想学什么AI工具，评论区告诉我～",
        ],
    },
    "list": {
        "name": "清单合集型",
        "opening": [
            "整理了{count}个GitHub爆火AI项目，每一个都能提升效率！",
            "2026年必收藏的{count}个AI开源项目，{stars_avg}星起步！",
            "刷了一周GitHub，选出这{count}个最值得用的AI工具",
            "AI工具合集！{count}个{stars_avg}星以上的开源项目，免费好用！",
        ],
        "body": [
            "这{count}个项目覆盖了{categories}等方向",
            "每一个我都亲测过，按推荐度排序：",
            "{project_list}",
            "💡 建议：先从入门难度低的开始，循序渐进",
        ],
        "ending": [
            "收藏这一篇就够了！慢慢研究，有问题评论区问～",
            "你还用过哪些神仙AI工具？评论区补充！❤️",
            "关注我，每周更新AI工具合集，让你效率翻倍🔥",
        ],
    },
    "comparison": {
        "name": "对比测评型",
        "opening": [
            "用了{count}个同类AI工具，最后只留下了这一个！",
            "{name1} vs {name2}，哪个更好用？实测对比来了",
            "别再乱找了！{count}个AI工具横评，这个最值得用",
            "花了一周测试{count}个AI工具，结论很意外…",
        ],
        "body": [
            "📊 测试维度：上手难度、功能完整度、稳定性、社区活跃度",
            "{comparison_table}",
            "🏆 最终推荐：{winner}",
            "💡 选择建议：{recommendation}",
        ],
        "ending": [
            "适合自己的才是最好的！根据需求选择～",
            "你在用哪个？评论区聊聊使用感受❤️",
            "收藏起来，选工具的时候翻出来看看！",
        ],
    },
}


class AIContentGenerator:
    """AI资讯文案生成器"""

    def __init__(self):
        self.finder = GitHubTrendingFinder()

    def generate_from_project(self, project: GitHubProject,
                                template_type: str = "tool_review") -> Dict:
        """基于单个GitHub项目生成文案"""
        template = AI_COPY_TEMPLATES.get(template_type, AI_COPY_TEMPLATES["tool_review"])

        # 填充开头
        opening = random.choice(template["opening"])
        try:
            opening = opening.format(
                stars=self._format_stars(project.stars),
                forks=self._format_stars(project.forks),
                issues=project.open_issues,
                name=project.name,
                name1=project.name,
                name2="同类工具",
                count=1,
                description=project.description[:60] + "..." if len(project.description) > 60 else project.description,
                stars_avg=self._format_stars(project.stars),
            )
        except (KeyError, IndexError):
            # 如果模板有特殊参数，用通用开头
            opening = f"发现一个神仙AI工具！{self._format_stars(project.stars)}星，用了直接回不去了😭"

        # 填充正文
        body_lines = []
        for line in template["body"]:
            body_lines.append(line.format(
                name=project.name,
                description=project.description,
                why_viral=project.why_viral,
                use_cases="、".join(project.use_cases[:3]),
                target_audience=project.target_audience,
                difficulty=project.difficulty,
                stars=self._format_stars(project.stars),
                forks=self._format_stars(project.forks),
                issues=project.open_issues,
                prerequisites=self._get_prerequisites(project),
                step1=self._get_step(project, 1),
                step2=self._get_step(project, 2),
                step3=self._get_step(project, 3),
                count=1,
                categories=project.category,
                project_list="",
                stars_avg="",
                name1="",
                name2="",
                comparison_table="",
                winner=project.name,
                recommendation="",
            ))
        body = "\n".join(body_lines)

        # 填充结尾
        ending = random.choice(template["ending"])

        # 生成标签
        tags = self._generate_tags(project)

        # 组合完整文案
        full_body = f"{opening}\n\n{body}\n\n{ending}\n\n{tags}"

        # 生成标题变体
        title_variants = self._generate_title_variants(project, template_type)

        return {
            "project": project.to_dict(),
            "template_type": template["name"],
            "opening": opening,
            "body": body,
            "ending": ending,
            "tags": tags,
            "full_body": full_body,
            "word_count": len(full_body),
            "title_variants": title_variants,
            "cover_prompt": self._generate_cover_prompt(project),
        }

    def generate_list_content(self, projects: List[GitHubProject],
                                title: str = None) -> Dict:
        """生成清单合集型文案"""
        template = AI_COPY_TEMPLATES["list"]
        count = len(projects)
        avg_stars = sum(p.stars for p in projects) // count
        categories = "、".join(list(set(p.category.split("/")[0] for p in projects))[:3])

        # 生成项目列表
        project_list = ""
        for i, p in enumerate(projects, 1):
            project_list += f"\n{i}. {p.name}（{self._format_stars(p.stars)}星）\n   {p.description[:50]}...\n   👉 {p.url}\n"

        opening = random.choice(template["opening"]).format(
            count=count,
            stars_avg=self._format_stars(avg_stars),
        )

        body_lines = []
        for line in template["body"]:
            body_lines.append(line.format(
                count=count,
                categories=categories,
                project_list=project_list,
            ))
        body = "\n".join(body_lines)

        ending = random.choice(template["ending"])
        tags = "#AI工具 #GitHub #开源项目 #效率工具 #AI资讯 #程序员 #副业 #收藏"
        full_body = f"{opening}\n\n{body}\n\n{ending}\n\n{tags}"

        return {
            "template_type": "清单合集型",
            "projects_count": count,
            "opening": opening,
            "body": body,
            "ending": ending,
            "tags": tags,
            "full_body": full_body,
            "word_count": len(full_body),
            "projects": [p.to_dict() for p in projects],
        }

    def generate_batch(self, count: int = 5,
                        categories: List[str] = None) -> List[Dict]:
        """批量生成AI资讯内容"""
        projects = self.finder.get_top_projects(count * 2)  # 多取一些用于随机选择
        if categories:
            projects = [p for p in projects if any(c in p.category for c in categories)]

        selected = random.sample(projects, min(count, len(projects)))
        results = []

        template_types = list(AI_COPY_TEMPLATES.keys())
        # 跳过需要多项目的模板
        single_templates = [t for t in template_types if t not in ("list", "comparison")]
        for i, project in enumerate(selected):
            # 轮换使用不同模板
            template_type = single_templates[i % len(single_templates)]
            result = self.generate_from_project(project, template_type)
            results.append(result)

        return results

    def _format_stars(self, n: int) -> str:
        """格式化星数"""
        if n >= 10000:
            return f"{n/10000:.1f}万"
        elif n >= 1000:
            return f"{n/1000:.1f}k"
        return str(n)

    def _get_prerequisites(self, project: GitHubProject) -> str:
        """获取前置条件"""
        if project.difficulty == "低":
            return "一台电脑，会用浏览器就行"
        elif project.difficulty == "中":
            return "基础的命令行知识，会用Git"
        else:
            return "一定的编程基础，了解Python/Node.js"

    def _get_step(self, project: GitHubProject, step_num: int) -> str:
        """生成教程步骤"""
        steps = [
            f"打开项目地址 {project.url}，点击Star支持一下",
            "按照README中的安装说明，一行命令完成安装",
            "根据官方文档配置，5分钟就能跑起来",
            "探索更多功能，结合自己的需求定制",
        ]
        return steps[step_num - 1] if step_num <= len(steps) else "继续探索更多功能"

    def _generate_tags(self, project: GitHubProject) -> str:
        """生成标签"""
        base_tags = ["AI工具", "GitHub", "开源项目", "效率工具"]
        category_tags = project.category.split("/")[:2]
        topic_tags = project.topics[:2] if project.topics else []
        extra_tags = ["AI资讯", "程序员", "副业", "收藏"]

        all_tags = base_tags + category_tags + topic_tags + extra_tags
        # 去重
        seen = set()
        unique_tags = []
        for t in all_tags:
            if t not in seen and len(t) <= 10:
                seen.add(t)
                unique_tags.append(t)

        return " ".join(f"#{t}" for t in unique_tags[:8])

    def _generate_title_variants(self, project: GitHubProject,
                                   template_type: str) -> List[str]:
        """生成标题变体"""
        stars = self._format_stars(project.stars)
        name = project.name[:20]

        variants = [
            f"{stars}星！这个AI工具太绝了，效率直接翻倍",
            f"发现一个神仙AI工具！{stars}星，用了回不去",
            f"刷GitHub发现宝藏！{stars}星AI项目，强烈推荐",
            f"免费开源！{stars}星AI工具，小白也能用",
            f"AI圈又炸了！{stars}星项目正在刷屏",
        ]
        return variants[:5]

    def _generate_cover_prompt(self, project: GitHubProject) -> str:
        """生成封面AI绘图提示词"""
        return (
            f"小红书封面设计，科技感风格，竖版3:4比例，深蓝色渐变背景，"
            f"中央大号白色粗体文字'{project.name[:12]}'，"
            f"下方金色副标题'{self._format_stars(project.stars)}星开源AI工具'，"
            f"周围有代码符号、AI芯片、神经网络等科技元素装饰，"
            f"几何线条，未来感，高级感，文字清晰可读，高分辨率"
        )

    def get_template_list(self) -> List[Dict]:
        """获取所有文案模板列表"""
        return [
            {"key": k, "name": v["name"], "description": f"包含{len(v['opening'])}个开头模板"}
            for k, v in AI_COPY_TEMPLATES.items()
        ]
