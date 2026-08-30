"""GitHub热门AI项目发现与分析模块"""
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass, field, asdict


@dataclass
class GitHubProject:
    """GitHub项目模型"""
    id: Optional[int] = None
    name: str = ""
    full_name: str = ""
    description: str = ""
    url: str = ""
    language: str = ""
    stars: int = 0
    forks: int = 0
    open_issues: int = 0
    topics: List[str] = field(default_factory=list)
    created_at: str = ""
    updated_at: str = ""
    category: str = ""  # AI工具/Agent框架/提示词/编程助手/视频生成等
    value_score: float = 0.0  # 小红书分享价值评分
    why_viral: str = ""  # 为什么火
    target_audience: str = ""  # 目标用户
    use_cases: List[str] = field(default_factory=list)  # 使用场景
    difficulty: str = ""  # 入门难度：低/中/高
    added_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return asdict(self)


# 预设的高价值AI项目库（基于GitHub搜索结果）
PRESET_PROJECTS = [
    {
        "name": "system-prompts-and-models-of-ai-tools",
        "full_name": "x1xhlol/system-prompts-and-models-of-ai-tools",
        "description": "收集了Claude Code、Cursor、Devin、Manus、Windsurf、v0等所有主流AI工具的系统提示词、内部工具和AI模型",
        "url": "https://github.com/x1xhlol/system-prompts-and-models-of-ai-tools",
        "language": "Markdown",
        "stars": 143239,
        "forks": 34847,
        "topics": ["ai", "cursor", "system-prompts", "claude", "devin", "windsurf"],
        "category": "提示词/AI工具揭秘",
        "value_score": 98.0,
        "why_viral": "首次公开所有顶级AI工具的系统提示词，满足用户好奇心，可直接复制使用",
        "target_audience": "AI爱好者、提示词工程师、开发者",
        "use_cases": ["学习顶级AI工具的提示词设计", "优化自己的AI提示词", "了解AI工具内部工作原理"],
        "difficulty": "低",
    },
    {
        "name": "OpenMontage",
        "full_name": "calesthio/OpenMontage",
        "description": "全球首个开源AI视频制作系统，12条制作流水线，100+工具，700+Agent技能文件，把AI编码助手变成完整视频制作工作室",
        "url": "https://github.com/calesthio/OpenMontage",
        "language": "Python",
        "stars": 54445,
        "forks": 6755,
        "topics": ["agent", "ai", "video-generation", "text-to-video", "ffmpeg", "flux"],
        "category": "AI视频生成",
        "value_score": 95.0,
        "why_viral": "开源AI视频制作全流程，普通人也能用AI做专业视频，短视频创作者刚需",
        "target_audience": "短视频创作者、自媒体人、AI玩家",
        "use_cases": ["AI生成短视频", "自动剪辑", "AI配音", "视频封面生成"],
        "difficulty": "中",
    },
    {
        "name": "OpenSpec",
        "full_name": "Fission-AI/OpenSpec",
        "description": "规范驱动开发（SDD），用AI编码助手的新开发范式，先写规范再写代码，大幅提升AI编码质量",
        "url": "https://github.com/Fission-AI/OpenSpec",
        "language": "TypeScript",
        "stars": 66684,
        "forks": 4593,
        "topics": ["ai", "spec", "sdd", "engineering", "planning"],
        "category": "AI编程/开发范式",
        "value_score": 92.0,
        "why_viral": "解决AI编码助手乱写代码的痛点，提出规范驱动开发新范式，开发者社区热议",
        "target_audience": "程序员、AI编码工具用户、技术管理者",
        "use_cases": ["提升AI编码质量", "规范驱动开发", "项目文档自动生成"],
        "difficulty": "中",
    },
    {
        "name": "langflow",
        "full_name": "langflow-ai/langflow",
        "description": "可视化构建和部署AI Agent和工作流的强大工具，拖拽式操作，无需编码",
        "url": "https://github.com/langflow-ai/langflow",
        "language": "Python",
        "stars": 153890,
        "forks": 9964,
        "topics": ["agents", "chatgpt", "generative-ai", "llm", "multiagent"],
        "category": "AI Agent/无代码",
        "value_score": 90.0,
        "why_viral": "可视化拖拽构建AI Agent，零代码门槛，普通人也能搭建自己的AI助手",
        "target_audience": "产品经理、运营、非技术背景AI爱好者",
        "use_cases": ["搭建个人AI助手", "自动化工作流", "AI客服机器人"],
        "difficulty": "低",
    },
    {
        "name": "dify",
        "full_name": "langgenius/dify",
        "description": "一站式AI应用开发平台，支持Agent工作流、RAG管道，可云端部署或自托管",
        "url": "https://github.com/langgenius/dify",
        "language": "TypeScript",
        "stars": 153892,
        "forks": 24316,
        "topics": ["agent", "ai", "llm", "rag", "workflow"],
        "category": "AI应用开发平台",
        "value_score": 89.0,
        "why_viral": "开源版GPTs，功能强大且可自托管，企业和个人开发者首选AI应用平台",
        "target_audience": "开发者、企业IT、创业者",
        "use_cases": ["搭建企业知识库", "AI客服", "内部工具AI化"],
        "difficulty": "中",
    },
    {
        "name": "nanobot",
        "full_name": "HKUDS/nanobot",
        "description": "超轻量级开源个人AI Agent框架，Python编写，带WebUI，支持工具、记忆、MCP、多Agent工作流",
        "url": "https://github.com/HKUDS/nanobot",
        "language": "Python",
        "stars": 47533,
        "forks": 8387,
        "topics": ["agent-framework", "ai-agent", "mcp", "multi-agent", "personal-ai-assistant"],
        "category": "AI Agent/个人助手",
        "value_score": 88.0,
        "why_viral": "港大出品，轻量级个人AI Agent，功能全面且易部署，个人AI助手首选",
        "target_audience": "AI爱好者、效率控、开发者",
        "use_cases": ["个人AI助手", "自动化任务", "多Agent协作"],
        "difficulty": "中",
    },
    {
        "name": "CowAgent",
        "full_name": "zhayujie/CowAgent",
        "description": "开源超级AI助手和Agent框架，规划任务、运行工具和技能、带记忆自我进化，多模型多渠道，一行命令安装（原chatgpt-on-wechat）",
        "url": "https://github.com/zhayujie/CowAgent",
        "language": "Python",
        "stars": 46726,
        "forks": 10326,
        "topics": ["ai-agent", "chatgpt-on-wechat", "claude", "mcp", "skills"],
        "category": "AI Agent/个人助手",
        "value_score": 87.0,
        "why_viral": "原chatgpt-on-wechat升级版，国内用户基数大，支持微信/飞书等多渠道接入",
        "target_audience": "国内AI玩家、微信生态用户",
        "use_cases": ["微信AI机器人", "个人AI助手", "多渠道AI接入"],
        "difficulty": "中",
    },
    {
        "name": "context-mode",
        "full_name": "mksglu/context-mode",
        "description": "AI编码Agent上下文窗口优化工具，沙箱化工具输出（减少98%），持久化会话记忆，支持17个平台",
        "url": "https://github.com/mksglu/context-mode",
        "language": "TypeScript",
        "stars": 20251,
        "forks": 1474,
        "topics": ["claude-code", "context-mode", "mcp", "skills", "opencode"],
        "category": "AI编程/效率工具",
        "value_score": 85.0,
        "why_viral": "解决AI编码Agent上下文溢出痛点，减少98%工具输出，大幅提升编码效率",
        "target_audience": "程序员、Claude Code/Cursor用户",
        "use_cases": ["优化AI编码上下文", "提升长项目编码效率", "会话记忆持久化"],
        "difficulty": "低",
    },
    {
        "name": "LobsterAI",
        "full_name": "netease-youdao/LobsterAI",
        "description": "网易有道开源桌面级AI Agent，数据分析、幻灯片、文档、视频和网页研究，基于OpenClaw，可通过微信/飞书/钉钉远程控制",
        "url": "https://github.com/netease-youdao/LobsterAI",
        "language": "TypeScript",
        "stars": 5960,
        "forks": 950,
        "topics": ["agent", "ai-assistant", "automation", "desktop-app", "openclaw"],
        "category": "AI Agent/办公助手",
        "value_score": 84.0,
        "why_viral": "网易大厂出品，桌面级AI办公助手，支持微信/飞书远程控制，国内用户友好",
        "target_audience": "职场人、办公族、国内AI用户",
        "use_cases": ["AI办公助手", "自动做PPT", "数据分析", "远程控制电脑"],
        "difficulty": "低",
    },
    {
        "name": "Prompt_Engineering",
        "full_name": "NirDiamant/Prompt_Engineering",
        "description": "22种提示词工程技术，附带动手Jupyter Notebook教程，从基础概念到高级LLM应用策略",
        "url": "https://github.com/NirDiamant/Prompt_Engineering",
        "language": "Jupyter Notebook",
        "stars": 7820,
        "forks": 1018,
        "topics": ["ai", "chain-of-thought", "prompt-engineering", "llm", "tutorials"],
        "category": "提示词/教程",
        "value_score": 83.0,
        "why_viral": "系统整理22种提示词技术，带可运行教程，提示词学习者必备",
        "target_audience": "AI初学者、提示词爱好者、学生",
        "use_cases": ["系统学习提示词工程", "提升AI对话质量", "教学参考"],
        "difficulty": "低",
    },
    {
        "name": "KrillinAI",
        "full_name": "krillinai/KrillinAI",
        "description": "AI视频翻译配音工具，面向人类和AI Agent，100+语言全链路，CLI分阶段调用，适配抖音/小红书/B站/视频号/TikTok/YouTube",
        "url": "https://github.com/krillinai/KrillinAI",
        "language": "Go",
        "stars": 11290,
        "forks": 1078,
        "topics": ["dubbing", "video-translation", "tts", "video-transcription"],
        "category": "AI视频/翻译工具",
        "value_score": 86.0,
        "why_viral": "AI视频翻译配音全流程，跨境内容创作者刚需，支持国内所有短视频平台",
        "target_audience": "跨境电商、短视频创作者、自媒体人",
        "use_cases": ["视频翻译配音", "跨境内容本地化", "搬运海外视频"],
        "difficulty": "低",
    },
    {
        "name": "AionUi",
        "full_name": "iOfficeAI/AionUi",
        "description": "开源24/7 AI协作应用，支持Claude Code、Codex、OpenCode等20+CLI Agent，可自定义助手，组队协作",
        "url": "https://github.com/iOfficeAI/AionUi",
        "language": "TypeScript",
        "stars": 32425,
        "forks": 3331,
        "topics": ["agent-team", "ai", "claude-code", "cowork", "skills"],
        "category": "AI Agent/协作工具",
        "value_score": 82.0,
        "why_viral": "AI Agent团队协作界面，让多个AI助手一起工作，未来工作方式",
        "target_audience": "开发者、AI团队、技术管理者",
        "use_cases": ["多AI Agent协作", "AI团队管理", "24小时自动化开发"],
        "difficulty": "中",
    },
]


class GitHubTrendingFinder:
    """GitHub热门AI项目发现器"""

    def __init__(self, db=None):
        self.db = db
        self.projects = [GitHubProject(**p) for p in PRESET_PROJECTS]

    def get_all_projects(self) -> List[GitHubProject]:
        """获取所有预设项目"""
        return sorted(self.projects, key=lambda p: p.value_score, reverse=True)

    def get_top_projects(self, n: int = 10) -> List[GitHubProject]:
        """获取价值评分最高的N个项目"""
        return sorted(self.projects, key=lambda p: p.value_score, reverse=True)[:n]

    def get_by_category(self, category: str) -> List[GitHubProject]:
        """按分类获取项目"""
        return [p for p in self.projects if category in p.category]

    def get_categories(self) -> List[str]:
        """获取所有分类"""
        cats = set()
        for p in self.projects:
            cats.add(p.category)
        return sorted(list(cats))

    def search_projects(self, keyword: str) -> List[GitHubProject]:
        """搜索项目"""
        keyword = keyword.lower()
        results = []
        for p in self.projects:
            if (keyword in p.name.lower() or
                keyword in p.description.lower() or
                keyword in p.category.lower() or
                any(keyword in t.lower() for t in p.topics)):
                results.append(p)
        return results

    def get_newest_projects(self, days: int = 90) -> List[GitHubProject]:
        """获取近期新项目（按创建时间）"""
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        return [p for p in self.projects if p.created_at >= cutoff]

    def generate_digest(self, n: int = 5) -> Dict:
        """生成项目精选摘要"""
        top = self.get_top_projects(n)
        return {
            "generated_at": datetime.now().isoformat(),
            "count": len(top),
            "projects": [
                {
                    "name": p.name,
                    "stars": p.stars,
                    "category": p.category,
                    "description": p.description,
                    "why_viral": p.why_viral,
                    "value_score": p.value_score,
                    "url": p.url,
                }
                for p in top
            ],
        }

    def format_stars(self, n: int) -> str:
        """格式化星数"""
        if n >= 10000:
            return f"{n/10000:.1f}万"
        elif n >= 1000:
            return f"{n/1000:.1f}k"
        return str(n)
